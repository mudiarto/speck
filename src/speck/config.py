"""Repository configuration from ``speck.toml``.

Data layer: reads one small file, depends only on the standard library.

implements: DES-model, REQ-PARSE-005@1, REQ-CHANGE-006@1, REQ-LOOP-007@1
"""

from __future__ import annotations

import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_FILE = "speck.toml"
INDEX_DIR = ".speck"
TEMPLATE_DIR_ENV = "SPECK_TEMPLATES"


@dataclass(frozen=True)
class LoopConfig:
    """Settings for ``speck-loop``.

    Holds the agent command, the verify commands and the retry limits, so the loop
    reads them from one place instead of hardcoding them.

    WHY ``agent`` is a command list: the loop runs any agent that takes the prompt
    as its last argument, not only Claude Code (ADR-0006).

    Attributes:
        agent: Command words to start the agent; the prompt is appended last.
        verify: Shell commands that must pass before an item counts as done.
        max_iterations: Upper bound on loop rounds in one run.
        max_attempts: Upper bound on tries for one work item.
        approve: Approval policy name passed to the agent's prompt.

    implements: REQ-LOOP-007@1
    """

    agent: tuple[str, ...] = ("claude", "-p")
    verify: tuple[str, ...] = ("speck-check --strict",)
    max_iterations: int = 50
    max_attempts: int = 3
    # WHY a name and not a switch: the agent's prompt carries it, and the skills
    # explain what each policy allows (ADR-0007).
    approve: str = "promises"


@dataclass(frozen=True)
class Config:
    """Where speck looks for the spec, code, tests and layers.

    Globs are relative to the repo root. Defaults let a repo work without a
    ``speck.toml``.

    Attributes:
        spec_dir: Folder that holds the spec.
        code_globs: Glob patterns for code files.
        test_globs: Glob patterns for test files.
        layers: Layer name to glob patterns, for impact ordering.
        loop: Settings for ``speck-loop``.
        template_dir: Personal template folder, or None.

    implements: REQ-PARSE-005@1, REQ-CHANGE-006@1
    """

    spec_dir: str = "speck"
    code_globs: tuple[str, ...] = ("src/**/*.py",)
    test_globs: tuple[str, ...] = ("tests/**/*.py",)
    # WHY layers: impact lists follow layer order (REQ-CHANGE-002), and only
    # the repo knows which of its paths are data, logic or interface.
    layers: dict[str, tuple[str, ...]] = field(default_factory=dict)
    loop: LoopConfig = field(default_factory=LoopConfig)
    # WHY not in speck.toml: personal templates belong to the user, not the repo
    # (REQ-CHANGE-006); the commands fill this from the environment.
    template_dir: str | None = None

    LAYER_ORDER = ("data", "logic", "interface")


def parse_loop_config(table: dict[str, object]) -> LoopConfig:
    """Build a LoopConfig from the ``[loop]`` table; missing keys keep their defaults.

    Args:
        table: The parsed ``[loop]`` TOML table.

    Returns:
        A LoopConfig with each missing key set to its default.

    Raises:
        ValueError: If a numeric key is not a number.
        TypeError: If a list key is not a list of strings or a number key has no number.

    implements: REQ-LOOP-007@1

    >>> parse_loop_config({"max_attempts": 5}).max_attempts
    5
    >>> parse_loop_config({}).agent
    ('claude', '-p')
    """
    defaults = LoopConfig()
    return LoopConfig(
        # WHY ignores: TOML values are untyped here and a wrong type must still raise
        # at this boundary, so we keep the plain conversion (REQ-LOOP-007).
        agent=tuple(table.get("agent", defaults.agent)),  # pyrefly: ignore[bad-argument-type]
        verify=tuple(table.get("verify", defaults.verify)),  # pyrefly: ignore[bad-argument-type]
        max_iterations=int(table.get("max_iterations", defaults.max_iterations)),  # pyrefly: ignore[bad-argument-type]
        max_attempts=int(table.get("max_attempts", defaults.max_attempts)),  # pyrefly: ignore[bad-argument-type]
        approve=str(table.get("approve", defaults.approve)),
    )


def parse_config(text: str) -> Config:
    """Build a Config from TOML text; missing keys keep their defaults.

    Args:
        text: The contents of ``speck.toml``.

    Returns:
        The parsed Config.

    Raises:
        tomllib.TOMLDecodeError: If the text is not valid TOML.

    implements: REQ-PARSE-005@1

    >>> parse_config('[speck]\\nspec_dir = "docs"').spec_dir
    'docs'
    >>> parse_config("").code_globs
    ('src/**/*.py',)
    >>> parse_config('[loop]\\nverify = ["make test"]').loop.verify
    ('make test',)
    """
    document = tomllib.loads(text)
    table = document.get("speck", {})
    defaults = Config()
    layer_table = table.get("layers", {})
    return Config(
        spec_dir=table.get("spec_dir", defaults.spec_dir),
        code_globs=tuple(table.get("code", defaults.code_globs)),
        test_globs=tuple(table.get("tests", defaults.test_globs)),
        layers={name: tuple(globs) for name, globs in layer_table.items()},
        loop=parse_loop_config(document.get("loop", {})),
    )


def load_config(root: Path) -> Config:
    """Read ``speck.toml`` at ``root``, or return the defaults when it is absent.

    Args:
        root: The repository root.

    Returns:
        The parsed Config, or the defaults when there is no file.

    implements: REQ-PARSE-005@1
    """
    config_path = root / CONFIG_FILE
    if not config_path.is_file():
        return Config()
    return parse_config(config_path.read_text(encoding="utf-8"))


def personal_template_dir(environ: Mapping[str, str]) -> str | None:
    """The user's personal template folder, whether or not it exists.

    Pure on purpose: the caller passes the environment, so tests need no real one.

    Args:
        environ: Environment variables, such as ``os.environ``.

    Returns:
        The folder path, or None when neither the override, XDG nor HOME is set.

    implements: REQ-CHANGE-006@1

    >>> personal_template_dir({"SPECK_TEMPLATES": "/t", "HOME": "/h"})
    '/t'
    >>> personal_template_dir({"XDG_CONFIG_HOME": "/x", "HOME": "/h"})
    '/x/speck/templates'
    >>> personal_template_dir({"HOME": "/h"})
    '/h/.config/speck/templates'
    """
    if environ.get(TEMPLATE_DIR_ENV):
        return environ[TEMPLATE_DIR_ENV]
    config_home = environ.get("XDG_CONFIG_HOME") or (f"{environ['HOME']}/.config" if environ.get("HOME") else None)
    return f"{config_home}/speck/templates" if config_home else None
