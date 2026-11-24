"""List the files a change makes stale, in layer order.

For each ID the change modifies or removes, lists every design, code and test
link whose pin is older than the ID's current revision, has no pin, or points at
a removed item. With --write, appends the list to the change's tasks.md.

EXAMPLES
    speck-impact CHG-2026-12-10-late-completion
    speck-impact CHG-2026-12-10-late-completion --write
    speck-impact CHG-2026-12-10-late-completion --write --dry-run

IO CONTRACT
    stdout  one impacted link per line: [layer] FILE:LINE relation ID@pin -> @current (reason)
    stderr  errors and the tasks.md note.

EXIT CODES
    0  success (including no impact)
    1  unknown change, or tasks.md could not be written
    2  usage error
"""
# implements: REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-003@1, DES-cli

from __future__ import annotations

from dataclasses import asdict
from datetime import date
from pathlib import PurePosixPath
from typing import Annotated

from cyclopts import Parameter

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
from speck.queries import impact
from speck.scaffold import apply_writes, plan_impact_tasks

app = make_app("speck-impact", __doc__)


@app.default
def impact_command(
    change_id: str,
    /,
    *,
    write: Annotated[bool, Parameter(negative="", help="Append the list to the change's tasks.md.")] = False,
    dry_run: DryRunFlag = False,
    root: RootOption = ".",
    json_output: JsonFlag = False,
) -> int:
    """List the files a change makes stale, and optionally append them to tasks.md.

    Parameters
    ----------
    change_id
        The change, for example CHG-2026-12-10-late-completion.

    implements: REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-003@1
    """
    output = Output("speck-impact", json_output)
    workspace = load_workspace(root)
    entries = impact(workspace.repo, change_id, workspace.config)
    if entries is None:
        output.error(f"no such change: {change_id}", change_id=change_id)
        return EXIT_FAILURE
    for entry in entries:
        pin = f"@{entry.pinned_rev}" if entry.pinned_rev is not None else ""
        current = f" -> @{entry.current_rev}" if entry.current_rev is not None and entry.reason != "removed" else ""
        output.result(
            f"[{entry.layer}] {entry.path}:{entry.line} {entry.relation} {entry.target_id}{pin}{current} ({entry.reason})",
            **asdict(entry),
        )
    if write and entries:
        change = workspace.repo.item(change_id)
        assert change is not None  # impact() returned entries, so the change exists
        tasks_path = str(PurePosixPath(change.source.path).parent / "tasks.md")
        writes = plan_impact_tasks(tasks_path, entries, date.today())
        if dry_run:
            output.note(f"would append {len(entries)} tasks to {tasks_path}")
            return EXIT_OK
        try:
            apply_writes(workspace.root, writes)
        except OSError as os_error:
            output.error(os_error.strerror or str(os_error), path=tasks_path)
            return EXIT_FAILURE
        output.note(f"appended {len(entries)} tasks to {tasks_path}")
    elif not entries:
        output.note(f"nothing is stale for {change_id}")
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-CHANGE-001@1
    """
    main_for(app)
