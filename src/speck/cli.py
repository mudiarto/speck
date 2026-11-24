"""Shared command-line plumbing: the Output object, loading a repo, running an app.

Interface layer. Follows the owner's pippy interface contract: results on stdout,
diagnostics on stderr, ``--json`` for JSON Lines, ``--help --json`` for a
machine-readable description, exit codes 0/1/2 (ADR-0002).

implements: DES-cli, QUAL-001@1, QUAL-002@1, CONV-CODE-003
"""

from __future__ import annotations

import json
import os
import signal
import sys
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Annotated

from cyclopts import App, CycloptsError, Parameter

from speck import __version__
from speck.config import Config, load_config, personal_template_dir
from speck.model import Repo
from speck.parse import build_repo

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2

# WHY shared types: every command spells these options the same way, so help
# text and flags never drift apart (QUAL-001).
# Reusable annotated option types, so every command spells them the same way.
JsonFlag = Annotated[bool, Parameter(name="--json", negative="", help="JSON Lines on stdout, JSON errors on stderr.")]
DryRunFlag = Annotated[
    bool, Parameter(name=["--dry-run", "-n"], negative="", help="Report what would change; write nothing.")
]
RootOption = Annotated[str, Parameter(name=["--root", "-C"], help="Repository root.")]


@dataclass(frozen=True)
class Output:
    """The ONLY place that writes to stdout or stderr (CONV-CODE-003).

    Keeping every write here lets agents parse stdout safely: results go to
    stdout, diagnostics to stderr, and ``--json`` switches both to JSON.

    Attributes:
        tool_name: Command name used as the prefix of human error lines.
        json_mode: When True, results and errors are JSON Lines.

    implements: QUAL-001@1, QUAL-002@1, CONV-CODE-003
    """

    tool_name: str
    json_mode: bool = False

    def result(self, human_text: str, **fields: object) -> None:
        """Print a result to stdout.

        Args:
            human_text: The text shown in normal mode.
            **fields: The machine-readable form, printed as one JSON line in JSON mode.
        """
        print(json.dumps(fields, default=str) if self.json_mode else human_text)

    def error(self, message: str, **details: object) -> None:
        """Print a diagnostic to stderr, never mixed into results.

        Args:
            message: What went wrong.
            **details: Extra fields, shown only in JSON mode.
        """
        if self.json_mode:
            print(json.dumps({"error": message, **details}, default=str), file=sys.stderr)
        else:
            print(f"{self.tool_name}: {message}", file=sys.stderr)

    def note(self, message: str) -> None:
        """Print human-only progress or summary text to stderr so stdout stays clean.

        Args:
            message: The text; dropped entirely in JSON mode.
        """
        if not self.json_mode:
            print(message, file=sys.stderr)


@dataclass(frozen=True)
class Workspace:
    """One parsed repository for one run: its root, config and parsed items.

    Attributes:
        root: Absolute repository root.
        config: The run's configuration.
        repo: The parsed repository.

    implements: DES-cli
    """

    root: Path
    config: Config
    repo: Repo

    def read_text(self, relative_path: str) -> str:
        """Read a repo-relative file as UTF-8, replacing bytes that do not decode.

        Args:
            relative_path: Path relative to the repo root.

        Returns:
            The file contents.
        """
        return (self.root / relative_path).read_text(encoding="utf-8", errors="replace")


def load_run_config(root_path: Path) -> Config:
    """The repo's ``speck.toml`` plus the user's personal template folder.

    WHY here and not in config: reading the environment is I/O, and the interface
    layer is where I/O belongs (CONV-CODE-004).

    Args:
        root_path: The repository root.

    Returns:
        The repo's Config with ``template_dir`` filled from the environment.

    implements: REQ-CHANGE-006@1
    """
    return replace(load_config(root_path), template_dir=personal_template_dir(os.environ))


def load_workspace(root: str) -> Workspace:
    """Parse the repository at ``root`` once for this run.

    Args:
        root: Path to the repository root, as typed by the user.

    Returns:
        The Workspace with config and parsed repo.

    implements: DES-cli
    """
    root_path = Path(root).resolve()
    config = load_run_config(root_path)
    return Workspace(root_path, config, build_repo(root_path, config))


def make_app(name: str, doc: str | None) -> App:
    """Build a cyclopts App whose help text is the command module's docstring.

    Args:
        name: The command name.
        doc: The command module's docstring, or None.

    Returns:
        The configured App.

    implements: DES-cli
    """
    return App(name=name, help=doc or "", help_format="plaintext", version=__version__)


def describe_app(app: App) -> dict[str, object]:
    """Machine-readable self-description for ``--help --json``.

    WHY generated from the cyclopts app: it cannot drift from the real CLI.

    Args:
        app: The command's App.

    Returns:
        A dict with name, version, summary, description, parameters and exit codes.

    implements: QUAL-001@1
    """
    summary, _blank, description = (app.help or "").strip().partition("\n")
    parameters = []
    for argument in app.assemble_argument_collection(parse_docstring=True):
        if argument.parameter.parse is False or argument.parameter.show is False:
            continue
        default = argument.field_info.default
        parameters.append(
            {
                "names": list(argument.names),
                "type": getattr(argument.hint, "__name__", str(argument.hint)),
                "required": argument.required,
                "default": default if isinstance(default, str | int | float | bool) else None,
                "help": argument.parameter.help or "",
            }
        )
    return {
        "name": app.name[0],
        "version": __version__,
        "summary": summary,
        "description": description.strip(),
        "parameters": parameters,
        "exit_codes": {
            str(EXIT_OK): "success",
            str(EXIT_FAILURE): "runtime failure or failed check",
            str(EXIT_USAGE): "usage error",
        },
    }


def run_app(app: App, arguments: Sequence[str] | None = None) -> int:
    """Run ``app`` and turn its outcome into an exit code (QUAL-002).

    Args:
        app: The command's App.
        arguments: Command-line words; defaults to ``sys.argv[1:]``.

    Returns:
        The process exit code: 0, 1 or 2.

    implements: QUAL-001@1, QUAL-002@1
    """
    arguments = list(sys.argv[1:] if arguments is None else arguments)
    # WHY intercepted here: cyclopts answers --help itself before any command
    # runs, so the JSON variant has to be handled first.
    if "--json" in arguments and ("--help" in arguments or "-h" in arguments):
        print(json.dumps(describe_app(app)))
        return EXIT_OK
    try:
        exit_code = app(arguments, exit_on_error=False, result_action="return_value")
    except CycloptsError:
        return EXIT_USAGE  # cyclopts has already explained the problem on stderr
    return exit_code if isinstance(exit_code, int) else EXIT_OK


def main_for(app: App) -> None:
    """Console-script entry point shared by every command.

    Args:
        app: The command's App.

    implements: DES-cli
    """
    # WHY: `speck-matrix | head -1` should end quietly, not print BrokenPipeError.
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(run_app(app))
