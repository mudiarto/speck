"""Accept drafts: change their status line from draft to active.

Works on requirements, qualities, goals and conventions. An ADR is accepted by
writing its Decision section, not with this command.

EXAMPLES
    speck-accept REQ-TASK-008
    speck-accept REQ-TASK-008 REQ-TASK-009 --dry-run

IO CONTRACT
    stdout  one line per file: ACTION PATH IDS
    stderr  one line per refused ID.

EXIT CODES
    0  every ID accepted
    1  an ID is unknown or not a draft; no file was changed
    2  usage error
"""
# implements: REQ-LOOP-004@1, DES-cli

from __future__ import annotations

from speck.cli import (
    EXIT_FAILURE,
    EXIT_OK,
    DryRunFlag,
    JsonFlag,
    Output,
    RootOption,
    load_workspace,
    main_for,
    make_app,
)
from speck.scaffold import apply_writes, plan_accept

app = make_app("speck-accept", __doc__)


@app.default
def accept_command(
    *item_ids: str, dry_run: DryRunFlag = False, root: RootOption = ".", json_output: JsonFlag = False
) -> int:
    """Turn named drafts into active items by rewriting one status line each.

    Parameters
    ----------
    item_ids
        The draft IDs to accept.

    implements: REQ-LOOP-004@1
    """
    output = Output("speck-accept", json_output)
    workspace = load_workspace(root)
    writes, refusals = plan_accept(workspace.repo, workspace.read_text, list(item_ids))
    if refusals or not item_ids:
        for refusal in refusals or ["name at least one draft ID"]:
            output.error(refusal)
        return EXIT_FAILURE
    try:
        done = writes if dry_run else apply_writes(workspace.root, writes)
    except OSError as os_error:
        output.error(os_error.strerror or str(os_error))
        return EXIT_FAILURE
    for write in done:
        action = f"would {write.action}" if dry_run else write.action
        output.result(
            f"{action} {write.path} {write.item_id or ''}".rstrip(),
            action=write.action,
            path=write.path,
            item_ids=write.item_id,
        )
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-LOOP-004@1
    """
    main_for(app)
