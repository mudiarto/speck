"""Accept what waits on the user: drafts, draft changes and decisions an agent made.

- A draft requirement, scenario, quality, goal, convention or derived
  requirement becomes `status: active`.
- A draft change (CHG-...) becomes `status: approved`, so it can be built.
- A decision with `decided-by: agent` becomes `decided-by: user` (ADR-0018).

An open ADR is answered by writing its Decision section, not with this command.
`speck-inbox` lists everything this command can accept.

EXAMPLES
    speck-accept REQ-TASK-008
    speck-accept CHG-2026-12-10-late-completion
    speck-accept ADR-0018
    speck-accept REQ-TASK-008 REQ-TASK-009 --dry-run

IO CONTRACT
    stdout  one line per file: ACTION PATH IDS
    stderr  one line per refused ID.

EXIT CODES
    0  every ID accepted
    1  an ID is unknown or cannot be accepted; no file was changed
    2  usage error
"""
# implements: REQ-LOOP-004@2, DES-cli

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
    """Accept drafts, draft changes and agent decisions by rewriting one line each.

    Parameters
    ----------
    item_ids
        The IDs to accept.

    implements: REQ-LOOP-004@2
    """
    output = Output("speck-accept", json_output)
    workspace = load_workspace(root)
    writes, refusals = plan_accept(workspace.repo, workspace.read_text, list(item_ids))
    if refusals or not item_ids:
        for refusal in refusals or ["name at least one ID to accept"]:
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

    implements: REQ-LOOP-004@2
    """
    main_for(app)
