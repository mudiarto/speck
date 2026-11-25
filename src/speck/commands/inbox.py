"""List what waits on the user: drafts, changes to approve, decisions, clarifications, stuck tasks, spec gaps.

Each line names what the question blocks, so the user can answer the most
blocking ones first. Accept drafts, approve changes and confirm decisions an
agent made with `speck-accept <ID>`.

EXAMPLES
    speck-inbox
    speck-inbox --json

IO CONTRACT
    stdout  one line per item: KIND SOURCE TEXT [blocks: IDS], or JSON Lines.
    stderr  a count.

EXIT CODES
    0  success, empty or not
    2  usage error
"""
# implements: REQ-LOOP-003@2, DES-cli

from __future__ import annotations

from speck.cli import EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.progress import inbox

app = make_app("speck-inbox", __doc__)


@app.default
def inbox_command(*, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Print what waits on the user, one line per entry.

    Args:
        root: Repository root.
        json_output: Print JSON Lines.

    Returns:
        The process exit code, always success.

    implements: REQ-LOOP-003@2
    """
    output = Output("speck-inbox", json_output)
    workspace = load_workspace(root)
    found = inbox(workspace.repo, workspace.read_text)
    for entry in found:
        blocks = f"  [blocks: {', '.join(entry.blocks)}]" if entry.blocks else ""
        output.result(
            f"{entry.kind:<14} {entry.source}  {entry.text}{blocks}",
            kind=entry.kind,
            source=str(entry.source),
            item_id=entry.item_id,
            text=entry.text,
            blocks=list(entry.blocks),
        )
    output.note(f"{len(found)} item(s) waiting on you")
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-LOOP-003@2
    """
    main_for(app)
