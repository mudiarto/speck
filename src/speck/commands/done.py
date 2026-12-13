"""Close a change: refuse while anything is stale or the strict check fails, then set its status to done.

Runs the same impact list as speck-impact and the same rules as
speck-check --strict. When both pass, it sets `status: done` on the status line
in the front matter of the change's proposal.md. This is the only edit it makes;
no other character of the file changes (QUAL-003).

EXAMPLES
    speck-done CHG-LATE_COMPLETION-20261210
    speck-done CHG-LATE_COMPLETION-20261210 --dry-run

IO CONTRACT
    stdout  stale items (impact format) or failing findings (check format), or the edit made
    stderr  one line saying why the change was not closed.

EXIT CODES
    0  the change is now done (or would be, with --dry-run)
    1  unknown change, missing proposal, already done, stale items, or a failed strict check
    2  usage error
"""
# implements: REQ-CHANGE-007@1, QUAL-003@2, DES-CLI

from __future__ import annotations

from speck.cli import (
    EXIT_FAILURE,
    EXIT_OK,
    DryRunFlag,
    JsonFlag,
    Output,
    RootOption,
    Workspace,
    load_workspace,
    main_for,
    make_app,
)
from speck.model import Item, Kind, Level
from speck.queries import impact
from speck.rules import check, check_failed
from speck.scaffold import apply_writes, change_folder_name, plan_close_change

app = make_app("speck-done", __doc__)


def _find_change(workspace: Workspace, change_id: str) -> tuple[Item | None, str | None]:
    """Find the change item, or say why there is none: unknown ID or missing proposal.

    WHY look at the folder: a folder without a proposal.md has no item to find, but
    the user should hear "missing proposal", not "unknown change" (REQ-CHANGE-007.6).
    """
    item = workspace.repo.item(change_id)
    if item is not None and item.kind is Kind.CHANGE:
        return item, None
    # WHY the shared rule: it accepts only a well-formed ID, so no slash or ".." reaches
    # the path, and it matches the folder speck-new wrote (ADR-0019).
    folder_name = change_folder_name(change_id)
    if folder_name is not None:
        folder = workspace.root / workspace.config.spec_dir / "changes" / folder_name
        if folder.is_dir():
            return None, f"{change_id} has no proposal.md in {folder.relative_to(workspace.root)}"
    return None, f"no such change: {change_id}"


@app.default
def done_command(
    change_id: str,
    /,
    *,
    dry_run: DryRunFlag = False,
    root: RootOption = ".",
    json_output: JsonFlag = False,
) -> int:
    """Close a change by setting `status: done` in its proposal.md, if nothing is stale and the check passes.

    The one edit is the `status:` value in the proposal's front matter. Nothing else in the file changes.

    Parameters
    ----------
    change_id
        The change, for example CHG-LATE_COMPLETION-20261210.

    Returns:
        0 when the change is closed (or would be), 1 when it is not.

    implements: REQ-CHANGE-007@1
    """
    output = Output("speck-done", json_output)
    workspace = load_workspace(root)
    change, problem = _find_change(workspace, change_id)
    if change is None:
        output.error(problem or f"no such change: {change_id}", change_id=change_id)
        return EXIT_FAILURE
    try:
        writes, refusal = plan_close_change(workspace.read_text, change)
    except OSError as os_error:
        output.error(os_error.strerror or str(os_error), path=change.source.path)
        return EXIT_FAILURE
    if refusal:
        output.error(refusal, change_id=change_id)
        return EXIT_FAILURE
    stale = impact(workspace.repo, change_id, workspace.config) or []
    for entry in stale:
        output.result(
            f"[{entry.layer}] {entry.path}:{entry.line} {entry.relation} {entry.target_id} ({entry.reason})",
            path=entry.path,
            line=entry.line,
            target_id=entry.target_id,
            reason=entry.reason,
        )
    if stale:
        output.error(f"still stale: re-check these and move their pins ({change_id})", change_id=change_id)
        return EXIT_FAILURE
    findings = check(workspace.repo)
    if check_failed(findings, True):
        for finding in (found for found in findings if found.level is not Level.INFO):
            output.result(
                f"{finding.level.value:<7} {finding.rule:<20} {finding.source}  {finding.message}",
                level=finding.level.value,
                rule=finding.rule,
                item_id=finding.item_id,
            )
        output.error(f"speck-check --strict fails: {change_id} is not closed", change_id=change_id)
        return EXIT_FAILURE
    try:
        done = writes if dry_run else apply_writes(workspace.root, writes)
    except OSError as os_error:
        output.error(os_error.strerror or str(os_error), path=writes[0].path)
        return EXIT_FAILURE
    for write in done:
        action = "would set status: done in" if dry_run else "set status: done in"
        output.result(f"{action} {write.path} {change_id}", path=write.path, item_id=change_id)
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-CHANGE-007@1
    """
    main_for(app)
