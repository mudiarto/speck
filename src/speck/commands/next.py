"""Print the next work item for the build loop.

The first word is the kind: task, review, close-change, start-change, blocked or done.

EXAMPLES
    speck-next                   one line, for people and shell scripts
    speck-next --json            the same as one JSON object

IO CONTRACT
    stdout  one line: KIND DETAILS, or one JSON object with --json.
    stderr  errors.

EXIT CODES
    0  success (whatever the kind)
    2  usage error
"""
# implements: REQ-LOOP-005@1, REQ-LOOP-012@2, DES-cli

from __future__ import annotations

from speck.cli import EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.progress import next_work

app = make_app("speck-next", __doc__)


@app.default
def next_command(*, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Print the next work item for the build loop.

    Args:
        root: Repository root.
        json_output: Print one JSON object.

    Returns:
        The process exit code, always success.

    implements: REQ-LOOP-005@1, REQ-LOOP-012@2
    """
    output = Output("speck-next", json_output)
    workspace = load_workspace(root)
    work = next_work(workspace.repo, workspace.read_text, workspace.config.loop.review)
    output.result(
        work.describe(),
        kind=work.kind,
        change_id=work.change_id,
        gate=work.gate,
        task=work.task.text if work.task else None,
        source=str(work.task.source) if work.task else None,
        item_ids=list(work.item_ids),
        question_count=work.question_count,
    )
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-LOOP-005@1
    """
    main_for(app)
