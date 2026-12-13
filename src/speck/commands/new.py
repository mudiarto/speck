"""Create a new spec item from its template, with the next free ID.

KINDS
    req CAP "Title"        requirement appended to the capability's spec file
    adr "Title"            decision (or open question) file
    change "Title"         dated change folder with proposal.md and tasks.md
    design "Title"         component design file (<slug>.md)
    derived DES-ID "Title" derived requirement appended to its design's file
    tp "Title"             test plan file
    conv AREA "Title"      convention appended to conventions/<area>.md
    goal "Title"           product goal appended to product/vision.md

EXAMPLES
    speck-new req TASK "Recurring tasks"
    speck-new adr "Sync strategy"
    speck-new goal "Fast feedback"
    speck-new derived DES-STORE "Cache expires after 5 minutes"
    speck-new change "Late completion" --dry-run

IO CONTRACT
    stdout  one line per file: ACTION PATH ID
    stderr  errors.

EXIT CODES
    0  success
    1  a file could not be written, or the design for derived is unknown
    2  usage error (unknown kind, missing title)
"""
# implements: REQ-CHANGE-004@3, REQ-DERIVED-011@2, DES-CLI, DES-SCAFFOLD-001@1

from __future__ import annotations

from datetime import date
from typing import Literal

from speck.cli import (
    EXIT_FAILURE,
    EXIT_OK,
    EXIT_USAGE,
    DryRunFlag,
    JsonFlag,
    Output,
    RootOption,
    load_workspace,
    main_for,
    make_app,
)
from speck.scaffold import (
    PlannedWrite,
    apply_writes,
    plan_new_adr,
    plan_new_change,
    plan_new_convention,
    plan_new_derived,
    plan_new_design,
    plan_new_goal,
    plan_new_requirement,
    plan_new_test_plan,
)

app = make_app("speck-new", __doc__)

ItemKind = Literal["req", "adr", "change", "design", "derived", "tp", "conv", "goal"]
_NEEDS_GROUP = {"req", "conv", "derived"}


@app.default
def new_command(
    kind: ItemKind,
    /,
    *words: str,
    dry_run: DryRunFlag = False,
    root: RootOption = ".",
    json_output: JsonFlag = False,
) -> int:
    """Create a new spec item from its template with the next free ID.

    Parameters
    ----------
    kind
        What to create: req, adr, change, design, derived, tp, conv or goal.
    words
        CAP or AREA first for req and conv, the design ID first for derived, then the title.

    implements: REQ-CHANGE-004@3, REQ-DERIVED-011@2
    """
    output = Output("speck-new", json_output)
    needed = 2 if kind in _NEEDS_GROUP else 1
    if len(words) < needed:
        output.error(f"{kind} needs {'a group and ' if needed == 2 else ''}a title")
        return EXIT_USAGE
    workspace = load_workspace(root)
    repo, config, today = workspace.repo, workspace.config, date.today()
    title = " ".join(words[needed - 1 :])
    writes: list[PlannedWrite]
    if kind == "req":
        writes = plan_new_requirement(repo, config, words[0], title, None)
    elif kind == "conv":
        writes = plan_new_convention(repo, config, words[0], title)
    elif kind == "adr":
        writes = plan_new_adr(repo, config, title, today)
    elif kind in ("change", "design"):
        try:
            writes = plan_new_change(config, title, today) if kind == "change" else plan_new_design(config, title)
        except ValueError as bad_title:
            # WHY usage error: the title becomes the ID's NAME, which must start with a letter (ADR-0019).
            output.error(str(bad_title))
            return EXIT_USAGE
    elif kind == "derived":
        writes, refusal = plan_new_derived(repo, config, words[0], title)
        if refusal:
            output.error(refusal, item_id=words[0])
            return EXIT_FAILURE
    elif kind == "goal":
        writes = plan_new_goal(repo, config, title)
    else:
        writes = plan_new_test_plan(repo, config, title)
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
            item_id=write.item_id,
            dry_run=dry_run,
        )
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-CHANGE-004@3
    """
    main_for(app)
