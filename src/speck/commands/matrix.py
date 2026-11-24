"""Print the coverage matrix: each requirement with its designs, tests and code.

EXAMPLES
    speck-matrix                 Markdown table
    speck-matrix --gaps          only rows missing a design, test or code
    speck-matrix --json          one row per line, as JSON

IO CONTRACT
    stdout  a Markdown table, or JSON Lines with --json.
    stderr  errors.

EXIT CODES
    0  success
    2  usage error
"""
# implements: REQ-TRACE-003@1, DES-cli

from __future__ import annotations

from dataclasses import asdict
from typing import Annotated

from cyclopts import Parameter

from speck.cli import EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.queries import matrix

app = make_app("speck-matrix", __doc__)


@app.default
def matrix_command(
    *,
    root: RootOption = ".",
    gaps: Annotated[bool, Parameter(negative="", help="Only active rows missing a design, test or code.")] = False,
    json_output: JsonFlag = False,
) -> int:
    """Print the coverage matrix as a Markdown table or JSON rows.

    Args:
        root: Repository root.
        gaps: Only active rows missing a design, test or code.
        json_output: Print JSON Lines.

    Returns:
        The process exit code.

    implements: REQ-TRACE-003@1
    """
    output = Output("speck-matrix", json_output)
    rows = matrix(load_workspace(root).repo)
    if gaps:
        rows = [row for row in rows if row.status == "active" and not (row.designs and row.tests and row.code)]
    if json_output:
        for row in rows:
            output.result("", **asdict(row))
        return EXIT_OK
    table = ["| ID | Status | Rev | Designs | Tests | Code |", "| --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        cells = [", ".join(values) or "-" for values in (row.designs, row.tests, row.code)]
        table.append(f"| {row.id} | {row.status} | {row.rev} | {' | '.join(cells)} |")
    output.result("\n".join(table))
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-TRACE-003@1
    """
    main_for(app)
