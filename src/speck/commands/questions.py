"""List what only the user can settle: drafts, open decisions, clarifications, stuck tasks, spec gaps.

Each line names what the question blocks, so the user can answer the most
blocking ones first.

EXAMPLES
    speck-questions
    speck-questions --json

IO CONTRACT
    stdout  one line per question: KIND SOURCE TEXT [blocks: IDS], or JSON Lines.
    stderr  a count.

EXIT CODES
    0  success, with or without questions
    2  usage error
"""
# implements: REQ-LOOP-003@1, DES-cli

from __future__ import annotations

from speck.cli import EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.progress import questions

app = make_app("speck-questions", __doc__)


@app.default
def questions_command(*, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    output = Output("speck-questions", json_output)
    workspace = load_workspace(root)
    found = questions(workspace.repo, workspace.read_text)
    for question in found:
        blocks = f"  [blocks: {', '.join(question.blocks)}]" if question.blocks else ""
        output.result(
            f"{question.kind:<13} {question.source}  {question.text}{blocks}",
            kind=question.kind,
            source=str(question.source),
            item_id=question.item_id,
            text=question.text,
            blocks=list(question.blocks),
        )
    output.note(f"{len(found)} question(s)")
    return EXIT_OK


def main() -> None:
    main_for(app)
