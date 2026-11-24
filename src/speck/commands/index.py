"""Write every speck item and link to .speck/index.jsonl.

The index is a cache for agents and other tools. It is rebuilt from the spec,
code and tests on every run and is safe to delete.

EXAMPLES
    speck-index                  write .speck/index.jsonl, print counts
    speck-index --print          print the records instead of writing them
    speck-index --dry-run        report counts, write nothing

IO CONTRACT
    stdout  a summary line, or with --print one JSON record per line.
    stderr  errors.

EXIT CODES
    0  success
    1  the index could not be written
    2  usage error
"""
# implements: REQ-PARSE-006@1, DES-cli

from __future__ import annotations

import json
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
from speck.config import INDEX_DIR
from speck.queries import index_records

app = make_app("speck-index", __doc__)
INDEX_FILE = "index.jsonl"


@app.default
def index_command(
    *,
    root: RootOption = ".",
    print_records: Annotated[
        bool, Parameter(name="--print", negative="", help="Print records to stdout instead of writing.")
    ] = False,
    dry_run: DryRunFlag = False,
    json_output: JsonFlag = False,
) -> int:
    """Write the item and link index, or print it.

    The index is a cache for agents, rebuilt on every run.

    Args:
        root: Repository root.
        print_records: Print records to stdout instead of writing.
        dry_run: Report counts, write nothing.
        json_output: Print JSON Lines.

    Returns:
        The process exit code.

    implements: REQ-PARSE-006@1
    """
    output = Output("speck-index", json_output)
    workspace = load_workspace(root)
    records = list(index_records(workspace.repo))
    if print_records:
        # WHY always JSON: records are the machine format by definition.
        record_output = Output("speck-index", json_mode=True)
        for record in records:
            record_output.result("", **record)
        return EXIT_OK
    item_count = sum(1 for record in records if record["type"] == "item")
    link_count = len(records) - item_count
    index_path = workspace.root / INDEX_DIR / INDEX_FILE
    if not dry_run:
        try:
            index_path.parent.mkdir(parents=True, exist_ok=True)
            index_path.write_text(
                "".join(json.dumps(record, default=str) + "\n" for record in records), encoding="utf-8"
            )
        except OSError as os_error:
            output.error(os_error.strerror or str(os_error), path=str(index_path))
            return EXIT_FAILURE
    verb = "would write" if dry_run else "wrote"
    relative_path = index_path.relative_to(workspace.root).as_posix()
    output.result(
        f"{verb} {item_count} items and {link_count} links to {relative_path}",
        items=item_count,
        links=link_count,
        path=relative_path,
        written=not dry_run,
    )
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-PARSE-006@1
    """
    main_for(app)
