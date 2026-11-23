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
    """Settings for ``speck-loop`` (REQ-LOOP-007).

    WHY ``agent`` is a command list: the loop runs any agent that takes the prompt
    as its last argument, not only Claude Code (ADR-0006).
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
    """Where speck looks. Globs are relative to the repo root."""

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

    implements: REQ-LOOP-007@1

    >>> parse_loop_config({"max_attempts": 5}).max_attempts
    5
    >>> parse_loop_config({}).agent
    ('claude', '-p')
    """
    defaults = LoopConfig()
    return LoopConfig(
        agent=tuple(table.get("agent", defaults.agent)),  # type: ignore[arg-type]
        verify=tuple(table.get("verify", defaults.verify)),  # type: ignore[arg-type]
        max_iterations=int(table.get("max_iterations", defaults.max_iterations)),  # type: ignore[arg-type]
        max_attempts=int(table.get("max_attempts", defaults.max_attempts)),  # type: ignore[arg-type]
        approve=str(table.get("approve", defaults.approve)),
    )


def parse_config(text: str) -> Config:
    """Build a Config from TOML text; missing keys keep their defaults.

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
    """Read ``speck.toml`` at ``root``, or return the defaults when it is absent."""
    config_path = root / CONFIG_FILE
    if not config_path.is_file():
        return Config()
    return parse_config(config_path.read_text(encoding="utf-8"))


def personal_template_dir(environ: Mapping[str, str]) -> str | None:
    """The user's personal template folder, whether or not it exists.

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
