"""Repository configuration from ``speck.toml``.

Data layer: reads one small file, depends only on the standard library.

implements: DES-MODEL, REQ-PARSE-005@1, REQ-CHANGE-006@1, REQ-LOOP-007@1, REQ-LOOP-012@2
implements: REQ-CHECK-013@1, REQ-PARSE-009@1
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_FILE = "speck.toml"
INDEX_DIR = ".speck"
TEMPLATE_DIR_ENV = "SPECK_TEMPLATES"
REVIEW_GATES = ("design", "code")
# WHY two constants: a repo with no `format` predates versioning, which is 0.1
# (ADR-0020); FORMAT is what this speck reads. Bump it with a migration guide
# (CONV-CODE-007).
LEGACY_FORMAT = "0.1"
FORMAT = "0.2"
_FORMAT_PATTERN = re.compile(r"\d+\.\d+")


def format_key(version: str) -> tuple[int, ...]:
    """Turn a format version into a tuple that sorts by number, not by text.

    Args:
        version: A ``<major>.<minor>`` string.

    Returns:
        The parts as integers.

    implements: REQ-PARSE-009@1

    >>> format_key("0.10") > format_key("0.9")
    True
    """
    return tuple(int(part) for part in version.split("."))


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
        review: Review gates to run before an item counts as done; any of
            ``"design"`` and ``"code"``. Empty by default, so no gates run.

    implements: REQ-LOOP-007@1, REQ-LOOP-012@2
    """

    agent: tuple[str, ...] = ("claude", "-p")
    verify: tuple[str, ...] = ("speck-check --strict",)
    max_iterations: int = 50
    max_attempts: int = 3
    # WHY a name and not a switch: the agent's prompt carries it, and the skills
    # explain what each policy allows (ADR-0007).
    approve: str = "promises"
    # WHY empty: a repo that does not ask for review gates keeps today's behaviour
    # (REQ-LOOP-012.5).
    review: tuple[str, ...] = ()


@dataclass(frozen=True)
class Config:
    """Where speck looks for the spec, code, tests and layers.

    Globs are relative to the repo root. Defaults let a repo work without a
    ``speck.toml``.

    Attributes:
        spec_dir: Folder that holds the spec.
        code_globs: Glob patterns for code files.
        test_globs: Glob patterns for test files.
        doc_globs: Glob patterns for user docs, read for ``documents:`` tags.
        layers: Layer name to glob patterns, for impact ordering.
        loop: Settings for ``speck-loop``.
        template_dir: Personal template folder, or None.
        tag_line_length: Longest tag line before ``long-tag`` warns, or None for no limit.
        format: The repo's speck format version, ``LEGACY_FORMAT`` when unset.

    implements: REQ-PARSE-005@1, REQ-CHANGE-006@1, REQ-CHECK-013@1, REQ-PARSE-009@1
    implements: REQ-PARSE-010@1
    """

    spec_dir: str = "speck"
    code_globs: tuple[str, ...] = ("src/**/*.py",)
    test_globs: tuple[str, ...] = ("tests/**/*.py",)
    doc_globs: tuple[str, ...] = ("docs/**/*.md",)
    # WHY layers: impact lists follow layer order (REQ-CHANGE-002), and only
    # the repo knows which of its paths are data, logic or interface.
    layers: dict[str, tuple[str, ...]] = field(default_factory=dict)
    loop: LoopConfig = field(default_factory=LoopConfig)
    # WHY not in speck.toml: personal templates belong to the user, not the repo
    # (REQ-CHANGE-006); the commands fill this from the environment.
    template_dir: str | None = None
    # WHY None by default: line length is a project choice (REQ-CHECK-013.3).
    tag_line_length: int | None = None
    # WHY 0.1 by default: repos written before versioning have no key (REQ-PARSE-009.2).
    format: str = LEGACY_FORMAT

    LAYER_ORDER = ("data", "logic", "interface")


def parse_loop_config(table: dict[str, object]) -> LoopConfig:
    """Build a LoopConfig from the ``[loop]`` table; missing keys keep their defaults.

    Args:
        table: The parsed ``[loop]`` TOML table.

    Returns:
        A LoopConfig with each missing key set to its default.

    Raises:
        ValueError: If a numeric key is not a number, or ``review`` names a gate
            other than ``"design"`` or ``"code"``.
        TypeError: If a list key is not a list of strings or a number key has no number.

    implements: REQ-LOOP-007@1, REQ-LOOP-012@2

    >>> parse_loop_config({"max_attempts": 5}).max_attempts
    5
    >>> parse_loop_config({}).agent
    ('claude', '-p')
    """
    defaults = LoopConfig()
    raw_review = table.get("review", defaults.review)
    # WHY: a bare string would split into letters and give a baffling gate error (REQ-LOOP-012).
    if not isinstance(raw_review, (list, tuple)):
        raise TypeError(f"[loop] review must be a list of gate names, got {raw_review!r}")
    review = tuple(raw_review)
    # WHY reject unknown gates: a typo would silently skip a review the user asked for
    # (REQ-LOOP-012).
    for gate in review:
        if gate not in REVIEW_GATES:
            raise ValueError(f"unknown review gate {gate!r}; allowed: {', '.join(REVIEW_GATES)}")
    return LoopConfig(
        # WHY ignores: TOML values are untyped here and a wrong type must still raise
        # at this boundary, so we keep the plain conversion (REQ-LOOP-007).
        agent=tuple(table.get("agent", defaults.agent)),  # pyrefly: ignore[bad-argument-type]
        verify=tuple(table.get("verify", defaults.verify)),  # pyrefly: ignore[bad-argument-type]
        max_iterations=int(table.get("max_iterations", defaults.max_iterations)),  # pyrefly: ignore[bad-argument-type]
        max_attempts=int(table.get("max_attempts", defaults.max_attempts)),  # pyrefly: ignore[bad-argument-type]
        approve=str(table.get("approve", defaults.approve)),
        review=review,
    )


def parse_config(text: str) -> Config:
    """Build a Config from TOML text; missing keys keep their defaults.

    Args:
        text: The contents of ``speck.toml``.

    Returns:
        The parsed Config.

    Raises:
        tomllib.TOMLDecodeError: If the text is not valid TOML.
        ValueError: If ``tag_line_length`` is not a positive whole number, or
            ``format`` is not a ``<major>.<minor>`` string.

    implements: REQ-PARSE-005@1, REQ-CHECK-013@1, REQ-PARSE-009@1, REQ-PARSE-010@1

    >>> parse_config('[speck]\\nspec_dir = "docs"').spec_dir
    'docs'
    >>> parse_config("").code_globs
    ('src/**/*.py',)
    >>> parse_config('[speck]\\ndocs = ["manual/*.md"]').doc_globs
    ('manual/*.md',)
    >>> parse_config('[loop]\\nverify = ["make test"]').loop.verify
    ('make test',)
    >>> parse_config('[speck]\\ntag_line_length = 120').tag_line_length
    120
    >>> parse_config('[speck]\\nformat = "0.2"').format, parse_config('').format
    ('0.2', '0.1')
    """
    document = tomllib.loads(text)
    table = document.get("speck", {})
    defaults = Config()
    layer_table = table.get("layers", {})
    tag_line_length = table.get("tag_line_length")
    # WHY reject bool too: TOML true is a Python int and would mean a limit of 1.
    if tag_line_length is not None and (
        not isinstance(tag_line_length, int) or isinstance(tag_line_length, bool) or tag_line_length < 1
    ):
        raise ValueError(f"[speck] tag_line_length must be a positive whole number, got {tag_line_length!r}")
    repo_format = table.get("format", LEGACY_FORMAT)
    # WHY a string: as a TOML number 0.10 would read as 0.1 (ADR-0020).
    if not isinstance(repo_format, str) or not _FORMAT_PATTERN.fullmatch(repo_format):
        raise ValueError(f'[speck] format must be a string like "{FORMAT}", got {repo_format!r}')
    return Config(
        spec_dir=table.get("spec_dir", defaults.spec_dir),
        code_globs=tuple(table.get("code", defaults.code_globs)),
        test_globs=tuple(table.get("tests", defaults.test_globs)),
        doc_globs=tuple(table.get("docs", defaults.doc_globs)),
        layers={name: tuple(globs) for name, globs in layer_table.items()},
        loop=parse_loop_config(document.get("loop", {})),
        tag_line_length=tag_line_length,
        format=repo_format,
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
