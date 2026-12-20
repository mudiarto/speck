"""Browse the spec graph with fzf and open items in your editor.

Right arrow opens the links of the highlighted item, left goes back, ctrl-g jumps to
the groups, enter opens the editor at the item's file and line. The keys are shown in
the header. Needs fzf on the PATH and EDITOR set.

EXAMPLES
    speck-browse

IO CONTRACT
    stdout  nothing (fzf and the editor use the terminal).
    stderr  errors, such as fzf or EDITOR missing.

EXIT CODES
    0  success
    1  fzf or EDITOR missing, or the spec has no items
    2  usage error
"""
# implements: REQ-PICK-006@1, REQ-PICK-007@2, REQ-PICK-008@2, DES-PICK, DES-PICK-002@1, DES-PICK-004@1

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Annotated, Any

from cyclopts import Parameter

from speck.cli import EXIT_FAILURE, EXIT_OK, Output, RootOption, main_for, make_app
from speck.pick import (
    KEYS,
    State,
    bind_args,
    came_from,
    editor_command,
    fzf_action,
    go_home,
    go_left,
    go_right,
    header,
    lines_for,
    preview_for,
    state_from_dict,
    state_to_dict,
)

app = make_app("speck-browse", __doc__)
DIR_ENV = "SPECK_PICK_DIR"
_OUTPUT = Output("speck-browse")


def _python_module(module: str) -> list[str]:
    """Return the command that runs a speck command module with this Python."""
    return [sys.executable, "-m", module]


def load_graph_doc(root: str) -> dict[str, Any]:
    """Run ``speck-graph --json`` and return its document, the picker's only data.

    Args:
        root: Repository root.

    Returns:
        The graph document.

    Raises:
        RuntimeError: The graph command failed or printed something else.

    implements: REQ-PICK-008@2
    """
    done = subprocess.run(
        [*_python_module("speck.commands.graph"), "--json", "--root", root],
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or "speck-graph failed")
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"speck-graph printed bad JSON: {error}") from error


def _state_dir() -> Path:
    """Return the per-run folder named by the environment, set by the parent run."""
    value = os.environ.get(DIR_ENV)
    if not value:
        raise RuntimeError("this command is used by speck-browse itself")
    return Path(value)


def _load() -> tuple[dict[str, Any], State]:
    """Read the saved graph and state of this run."""
    folder = _state_dir()
    doc = json.loads((folder / "graph.json").read_text(encoding="utf-8"))
    return doc, state_from_dict(json.loads((folder / "state.json").read_text(encoding="utf-8")))


def _save(state: State) -> None:
    """Write the state of this run."""
    (_state_dir() / "state.json").write_text(json.dumps(state_to_dict(state)), encoding="utf-8")


def _callback() -> str:
    """Return the shell-quoted prefix fzf runs to call back into this command."""
    return shlex.join(_python_module("speck.commands.browse"))


@app.default
def pick_command(*, root: RootOption = ".") -> int:
    """Start the picker on the groups list.

    Args:
        root: Repository root.

    Returns:
        The process exit code.

    implements: REQ-PICK-001@2, REQ-PICK-007@2
    implements: DES-PICK-002@1
    """
    if shutil.which("fzf") is None:
        _OUTPUT.error("fzf was not found on the PATH; install it first")
        return EXIT_FAILURE
    if not os.environ.get("EDITOR"):
        _OUTPUT.error("EDITOR is not set; set it to your editor, for example nvim")
        return EXIT_FAILURE
    try:
        doc = load_graph_doc(root)
    except RuntimeError as error:
        _OUTPUT.error(str(error))
        return EXIT_FAILURE
    if not doc["nodes"]:
        _OUTPUT.error("the spec has no items")
        return EXIT_FAILURE
    with tempfile.TemporaryDirectory(prefix="speck-browse-") as folder:
        (Path(folder) / "graph.json").write_text(json.dumps(doc), encoding="utf-8")
        (Path(folder) / "state.json").write_text(json.dumps(state_to_dict(State())), encoding="utf-8")
        callback = _callback()
        command = [
            "fzf",
            "--delimiter=\t",
            "--with-nth=2..",
            "--layout=reverse",
            "--header",
            header(KEYS),
            "--preview-window=down,40%",
            "--preview",
            f"{callback} preview {{1}}",
            *bind_args(KEYS, callback),
        ]
        lines = "\n".join(lines_for(doc, State().view)) + "\n"
        subprocess.run(command, input=lines, text=True, env={**os.environ, DIR_ENV: folder}, check=False)
    return EXIT_OK


@app.command(show=False)
def step(action: str, line_id: str) -> int:
    """Move on in the saved state and print the fzf action that redraws the list.

    implements: DES-PICK-004@1
    """
    doc, state = _load()
    if action == "edit" and any(node["id"] == line_id for node in doc["nodes"]):
        # WHY execute and not become: fzf stays alive, so quitting the editor returns to the same list
        # and place (DES-PICK-004). Enter on a group has no file, so it opens the group like right.
        _OUTPUT.result(f"execute({_callback()} edit {shlex.quote(line_id)})")
        return EXIT_OK
    if action in ("right", "edit"):
        state = go_right(doc, state, line_id)
    elif action == "left":
        state = go_left(state)
    elif action == "home":
        state = go_home(state)
    else:
        _OUTPUT.error(f"unknown step: {action}")
        return EXIT_FAILURE
    _save(state)
    _OUTPUT.result(fzf_action(_callback(), state))
    return EXIT_OK


@app.command(show=False)
def emit() -> int:
    """Print the lines of the current list; fzf reloads from this."""
    doc, state = _load()
    _OUTPUT.result("\n".join(lines_for(doc, state.view)))
    _save(State(state.view, state.stack))  # WHY: a notice shows once, then clears.
    return EXIT_OK


@app.command(show=False)
def preview(line_id: str, columns: Annotated[int, Parameter(show=False)] = 0) -> int:
    """Print the tree preview of one line, so the user sees what the right arrow would open.

    implements: REQ-PICK-004@1
    """
    doc, _state = _load()
    width = columns or int(os.environ.get("FZF_PREVIEW_COLUMNS", "60"))
    text = preview_for(doc, line_id, width)
    if text:
        _OUTPUT.result(text)
    return EXIT_OK


@app.command(show=False)
def edit(line_id: str) -> int:
    """Replace this process (fzf's child) with the editor, opened on one node.

    implements: REQ-PICK-005@1
    """
    doc, state = _load()
    node = next((n for n in doc["nodes"] if n["id"] == line_id), None)
    if node is None:
        _OUTPUT.error(f"no such node: {line_id}")
        return EXIT_FAILURE
    command = editor_command(os.environ["EDITOR"], node, came_from(state))
    os.execvp(command[0], command)


def main() -> None:
    """Console-script entry point.

    implements: REQ-PICK-007@2
    """
    main_for(app)


if __name__ == "__main__":
    main()
