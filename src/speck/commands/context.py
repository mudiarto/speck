"""Print the spec text an agent needs for one or more IDs, as Markdown.

Includes each item's own section (a requirement with its scenarios), then the
designs, decisions, conventions and quality requirements linked to it, once each.

EXAMPLES
    speck-context REQ-CHECK-008
    speck-context REQ-CHANGE-001 REQ-CHANGE-002 > context.md

IO CONTRACT
    stdout  Markdown (with --json: one object {"markdown": ...}).
    stderr  errors, such as unknown IDs.

EXIT CODES
    0  success
    1  one or more IDs are unknown (known ones are still printed)
    2  usage error
"""
# implements: REQ-TRACE-002@2, DES-cli

from __future__ import annotations

from speck.cli import EXIT_FAILURE, EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.queries import context

app = make_app("speck-context", __doc__)


@app.default
def context_command(*item_ids: str, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Print the spec text an agent needs for the given IDs.

    Parameters
    ----------
    item_ids
        One or more IDs.

    implements: REQ-TRACE-002@2
    """
    output = Output("speck-context", json_output)
    workspace = load_workspace(root)
    exit_code = EXIT_OK
    for item_id in item_ids:
        if workspace.repo.item(item_id) is None:
            output.error(f"no such item: {item_id}", item_id=item_id)
            exit_code = EXIT_FAILURE
    markdown = context(workspace.repo, list(item_ids), workspace.read_text)
    if markdown:
        output.result(markdown.rstrip("\n"), markdown=markdown)
    return exit_code


def main() -> None:
    """Console-script entry point.

    implements: REQ-TRACE-002@2
    """
    main_for(app)
