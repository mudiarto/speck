"""Summarize progress: active requirements per state, inbox items, open changes.

EXAMPLES
    speck-status
    speck-status --json

IO CONTRACT
    stdout  one line per state, then inbox, open changes and complete: yes|no;
            or one JSON object with --json.
    stderr  errors.

EXIT CODES
    0  success, complete or not
    2  usage error
"""
# implements: REQ-LOOP-006@1, DES-cli

from __future__ import annotations

from speck.cli import EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.progress import summary

app = make_app("speck-status", __doc__)


@app.default
def status_command(*, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Print requirement counts per state, the inbox size and open changes.

    Args:
        root: Repository root.
        json_output: Print one JSON object.

    Returns:
        The process exit code, always success.

    implements: REQ-LOOP-006@1
    """
    output = Output("speck-status", json_output)
    workspace = load_workspace(root)
    result = summary(workspace.repo, workspace.read_text)
    lines = [f"{state:<13} {count}" for state, count in result.states.items()]
    lines += [
        f"{'inbox':<13} {result.question_count}",
        f"{'open changes':<13} {result.open_change_count}",
        f"complete: {'yes' if result.complete else 'no'}",
    ]
    output.result(
        "\n".join(lines),
        states=result.states,
        question_count=result.question_count,
        open_change_count=result.open_change_count,
        complete=result.complete,
    )
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-LOOP-006@1
    """
    main_for(app)
