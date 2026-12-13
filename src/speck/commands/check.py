"""Check that the spec, designs, decisions, tests and code agree.

EXAMPLES
    speck-check                 report findings; fail on errors
    speck-check --strict        fail on warnings too
    speck-check --json          one finding per line, as JSON

IO CONTRACT
    stdout  one finding per line: LEVEL RULE FILE:LINE MESSAGE
    stderr  a one-line summary (human mode only).

EXIT CODES
    0  no errors (and no warnings with --strict)
    1  the check failed
    2  usage error
"""
# implements: REQ-CHECK-011@1, REQ-CHECK-014@1, DES-CLI

from __future__ import annotations

from typing import Annotated

from cyclopts import Parameter

from speck.cli import EXIT_FAILURE, EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.model import Level
from speck.rules import check, check_failed, format_mismatch

app = make_app("speck-check", __doc__)


@app.default
def check_command(
    *,
    root: RootOption = ".",
    strict: Annotated[bool, Parameter(negative="", help="Treat warnings as failures.")] = False,
    quiet: Annotated[bool, Parameter(name=["--quiet", "-q"], negative="", help="Hide info findings.")] = False,
    json_output: JsonFlag = False,
) -> int:
    """Run every rule and print the findings, one per line.

    Exits 1 when the check failed, so CI and the build loop can gate on it.

    Args:
        root: Repository root.
        strict: Treat warnings as failures.
        quiet: Hide info findings.
        json_output: Print JSON Lines.

    Returns:
        The process exit code.

    implements: REQ-CHECK-011@1, REQ-CHECK-014@1
    """
    output = Output("speck-check", json_output)
    workspace = load_workspace(root)
    mismatch = format_mismatch(workspace.config.format)
    # WHY alone: in another format every ID looks dangling, so the rest would mislead
    # (REQ-CHECK-014).
    findings = [mismatch] if mismatch else check(workspace.repo)
    for finding in findings:
        if quiet and finding.level is Level.INFO:
            continue
        output.result(
            f"{finding.level.value:<7} {finding.rule:<20} {finding.source}  {finding.message}",
            level=finding.level.value,
            rule=finding.rule,
            source=str(finding.source),
            item_id=finding.item_id,
            message=finding.message,
        )
    counts = {level: sum(1 for finding in findings if finding.level is level) for level in Level}
    failed = check_failed(findings, strict)
    output.note(
        f"{'FAILED' if failed else 'ok'}: {counts[Level.ERROR]} errors, {counts[Level.WARNING]} warnings, "
        f"{counts[Level.INFO]} info across {len(workspace.repo.items)} items"
    )
    return EXIT_FAILURE if failed else EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-CHECK-011@1
    """
    main_for(app)
