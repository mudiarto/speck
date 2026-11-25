"""List what waits on the user: drafts, changes to approve or in flight, decisions, clarifications, stuck tasks, spec gaps.

Each entry names what it blocks, so the user can answer the most blocking ones
first. Accept drafts, approve changes and confirm decisions an agent made with
`speck-accept <ID>`. Open changes that are not drafts are listed so you can see
what is in flight or was never closed; they block nothing.

EXAMPLES
    speck-inbox
    speck-inbox --json

IO CONTRACT
    stdout  one block per entry: a divider line, then labelled lines
            kind, id, source, text, blocks (a line without a value is left out);
            or one JSON line per entry with --json.
    stderr  a count.

EXIT CODES
    0  success, empty or not
    2  usage error
"""
# implements: REQ-LOOP-003@3, DES-cli

from __future__ import annotations

from speck.cli import EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.progress import InboxItem, inbox

app = make_app("speck-inbox", __doc__)

# WHY ASCII dashes: output and docs stay plain ASCII (CONV-CODE-005).
_DIVIDER = "-" * 64
# Wide enough for the longest label, "source", plus a space.
_LABEL_WIDTH = 7


def format_entry(entry: InboxItem, number: int, total: int) -> str:
    """Lay out one inbox entry as a divider and labelled lines, for people to read.

    Args:
        entry: The inbox entry.
        number: Its position in the list, from 1.
        total: How many entries the list has.

    Returns:
        The block of lines, without a trailing newline. Labels whose value is
        empty (no ID, nothing blocked) are left out.

    implements: REQ-LOOP-003@3
    """
    labelled_values = [
        ("kind", entry.kind),
        ("id", entry.item_id or ""),
        ("source", str(entry.source)),
        ("text", entry.text),
        ("blocks", ", ".join(entry.blocks)),
    ]
    lines = [f"{_DIVIDER} {number} of {total}"]
    lines.extend(f"{label:<{_LABEL_WIDTH}} {value}" for label, value in labelled_values if value)
    return "\n".join(lines)


@app.default
def inbox_command(*, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Print what waits on the user, one block per entry.

    Args:
        root: Repository root.
        json_output: Print JSON Lines.

    Returns:
        The process exit code, always success.

    implements: REQ-LOOP-003@3
    """
    output = Output("speck-inbox", json_output)
    workspace = load_workspace(root)
    found = inbox(workspace.repo, workspace.read_text)
    for number, entry in enumerate(found, start=1):
        output.result(
            format_entry(entry, number, len(found)),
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

    implements: REQ-LOOP-003@3
    """
    main_for(app)
