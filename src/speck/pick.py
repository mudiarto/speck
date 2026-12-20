"""Lists, previews, navigation state and editor commands for ``speck-browse``.

Logic layer. Pure: every function takes the graph document that ``speck-graph
--json`` gives and returns text or data; the command runs fzf and the editor.
It never reads spec files (REQ-PICK-008).

implements: REQ-PICK-001@2, REQ-PICK-002@1, REQ-PICK-003@1, REQ-PICK-004@1, REQ-PICK-005@1, REQ-PICK-006@1
implements: REQ-PICK-008@2
implements: DES-PICK, DES-PICK-001@1, DES-PICK-003@1
"""

from __future__ import annotations

import os
import shlex
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

GraphDoc = Mapping[str, Any]

GROUPS = "groups"
GROUP = "group"
NEIGHBORS = "neighbors"
_EDITORS_WITH_SEARCH = frozenset({"vim", "nvim"})
_CODE_KINDS = frozenset({"code", "test"})


@dataclass(frozen=True)
class View:
    """One list the picker can show.

    Attributes:
        kind: ``groups``, ``group`` or ``neighbors``.
        subject: The group name or node ID the list is about; empty for ``groups``.

    implements: DES-PICK
    """

    kind: str = GROUPS
    subject: str = ""


@dataclass(frozen=True)
class State:
    """Where the user is: the list shown, the lists behind it and a one-line notice.

    Attributes:
        view: The list shown now.
        stack: The lists the user came through, oldest first.
        notice: A short message for the header, such as "no links".

    implements: DES-PICK
    """

    view: View = View()
    stack: tuple[View, ...] = ()
    notice: str = ""


@dataclass(frozen=True)
class Key:
    """One key binding and what it does.

    Attributes:
        fzf_key: The key as fzf names it, such as ``right``.
        label: What the header says it does.
        action: ``right``, ``left``, ``home``, ``edit`` or ``abort``.

    implements: DES-PICK
    """

    fzf_key: str
    label: str
    action: str


# WHY the only place keys are named: the fzf bindings and the on-screen header are
# both built from this tuple, so changing a key moves both (ADR-0015).
# implements: REQ-PICK-006@1
# implements: DES-PICK-001@1
KEYS: tuple[Key, ...] = (
    Key("right", "open links", "right"),
    Key("left", "back", "left"),
    Key("ctrl-g", "groups", "home"),
    Key("enter", "edit", "edit"),
    Key("esc", "quit", "abort"),
)


def state_to_dict(state: State) -> dict[str, Any]:
    """Return the JSON form of a state, for the per-run temp file."""
    return {
        "view": [state.view.kind, state.view.subject],
        "stack": [[view.kind, view.subject] for view in state.stack],
        "notice": state.notice,
    }


def state_from_dict(data: Mapping[str, Any]) -> State:
    """Rebuild a state saved by ``state_to_dict``.

    Raises:
        ValueError: The data is not a saved state.
    """
    try:
        return State(
            View(*data["view"]),
            tuple(View(*pair) for pair in data["stack"]),
            str(data["notice"]),
        )
    except (KeyError, TypeError) as error:
        raise ValueError(f"not a picker state: {error}") from error


def _nodes(doc: GraphDoc) -> dict[str, Mapping[str, Any]]:
    """Return the nodes of the document by ID."""
    return {node["id"]: node for node in doc["nodes"]}


def neighbors_of(doc: GraphDoc, node_id: str) -> list[Mapping[str, Any]]:
    """Every node linked to ``node_id``, whichever way the link points.

    Args:
        doc: The graph document.
        node_id: A node ID.

    Returns:
        The linked nodes, each once, sorted by group then ID (REQ-PICK-002).

    implements: REQ-PICK-002@1
    """
    nodes = _nodes(doc)
    ids = {edge["target"] for edge in doc["edges"] if edge["source"] == node_id}
    ids |= {edge["source"] for edge in doc["edges"] if edge["target"] == node_id}
    ids.discard(node_id)
    return sorted((nodes[i] for i in ids if i in nodes), key=lambda node: (node["group"], node["id"]))


def badge(node: Mapping[str, Any]) -> str:
    """Return the state badge of a node: its flags, else its state, plus ``?`` for a question.

    WHY flags first: they name every problem, while the state names only the first.

    implements: REQ-PICK-002@1
    """
    text = ",".join(node["flags"]) or (node["state"] or "")
    marks = [part for part in (f"[{text}]" if text else "", "?" if node["open_question"] else "") if part]
    return " ".join(marks)


def _clean(text: str) -> str:
    """Return ``text`` on one line, so a tab or newline in a title cannot split a list line."""
    return " ".join(text.split())


def node_line(node: Mapping[str, Any]) -> str:
    """Return ``id<TAB>display`` for one node; fzf shows only the display part.

    WHY the ID twice: fzf hands the hidden part back, so no one has to cut it out of the text.

    implements: REQ-PICK-002@1
    """
    display = "  ".join(part for part in (node["id"], _clean(node["title"]), badge(node)) if part)
    return f"{node['id']}\t{display}"


def lines_for(doc: GraphDoc, view: View) -> list[str]:
    """Return the fzf lines of one list.

    Args:
        doc: The graph document.
        view: Which list to build.

    Returns:
        ``id<TAB>display`` lines in group order (REQ-PICK-001, REQ-PICK-002).

    implements: REQ-PICK-001@2, REQ-PICK-002@1
    """
    if view.kind == GROUPS:
        counts = Counter(node["group"] for node in doc["nodes"])
        return [f"{group}\t{group} ({counts[group]})" for group in sorted(counts)]
    if view.kind == GROUP:
        members = sorted((n for n in doc["nodes"] if n["group"] == view.subject), key=lambda n: n["id"])
        return [node_line(node) for node in members]
    return [node_line(node) for node in neighbors_of(doc, view.subject)]


def preview_for(doc: GraphDoc, node_id: str, width: int = 60) -> str:
    """Return a small tree of a node and its neighbors (REQ-PICK-004).

    Args:
        doc: The graph document.
        node_id: The highlighted line's ID; a group name gives an empty preview.
        width: Longest line, in characters.

    Returns:
        The node, then each group of neighbors with ``ID  title [badge]`` lines.

    implements: REQ-PICK-004@1
    """
    node = _nodes(doc).get(node_id)
    if node is None:
        return ""
    lines = [node_line(node).split("\t", 1)[1]]
    last_group = ""
    for neighbor in neighbors_of(doc, node_id):
        if neighbor["group"] != last_group:
            last_group = neighbor["group"]
            lines.append(last_group)
        lines.append("  " + node_line(neighbor).split("\t", 1)[1])
    return "\n".join(line[:width] for line in lines)


def go_right(doc: GraphDoc, state: State, line_id: str) -> State:
    """Open the highlighted group, or the links of the highlighted node (REQ-PICK-001, 002).

    Args:
        doc: The graph document.
        state: Where the user is.
        line_id: The ID of the highlighted line.

    Returns:
        The new state; unchanged except for a notice when the node has no links.

    implements: REQ-PICK-001@2, REQ-PICK-002@1
    """
    if not line_id:
        return State(state.view, state.stack, "nothing selected")
    if state.view.kind == GROUPS:
        return State(View(GROUP, line_id), (*state.stack, state.view))
    if not neighbors_of(doc, line_id):
        return State(state.view, state.stack, f"{line_id} has no links")
    return State(View(NEIGHBORS, line_id), (*state.stack, state.view))


def go_left(state: State) -> State:
    """Return to the list before the last move; at the start, stay.

    implements: REQ-PICK-003@1
    """
    if not state.stack:
        return State(state.view, state.stack)
    return State(state.stack[-1], state.stack[:-1])


def go_home(_state: State) -> State:
    """Return to the groups list from any depth, so the user is never lost.

    implements: REQ-PICK-003@1
    """
    return State()


def came_from(state: State) -> str | None:
    """The node whose links the user is looking at, or None; used to search the editor.

    implements: REQ-PICK-005@1
    """
    return state.view.subject if state.view.kind == NEIGHBORS else None


def breadcrumb(state: State) -> str:
    """Return the path to the current list, such as ``groups > 1-GOAL > GOAL-006``."""
    return " > ".join([GROUPS, *(view.subject for view in (*state.stack[1:], state.view) if view.subject)])


def header(keys: tuple[Key, ...], state: State | None = None) -> str:
    """Return the on-screen header: every key with its action, then the path.

    Args:
        keys: The key table.
        state: Where the user is, for the path and a notice.

    Returns:
        Two or three lines of plain ASCII (REQ-PICK-006).

    implements: REQ-PICK-006@1
    """
    state = state or State()
    lines = ["  ".join(f"{key.fzf_key}: {key.label}" for key in keys), breadcrumb(state)]
    if state.notice:
        lines.append(state.notice)
    return "\n".join(lines)


def bind_args(keys: tuple[Key, ...], callback: str) -> list[str]:
    """Return the fzf ``--bind`` arguments built from the key table (REQ-PICK-006.2).

    Args:
        keys: The key table.
        callback: The shell-quoted command prefix that calls back into speck-browse.

    Returns:
        Alternating ``--bind`` flags and values.

    implements: REQ-PICK-006@1
    """
    args: list[str] = []
    for key in keys:
        if key.action == "abort":
            action = "abort"
        else:
            action = f"transform({callback} step {key.action} {{1}})"
        args += ["--bind", f"{key.fzf_key}:{action}"]
    return args


def fzf_action(callback: str, state: State) -> str:
    """Return the fzf action that redraws the list and header after a move.

    WHY one transform action: the state is written before this text is printed, so
    the reload and the header can never run against the old state (REQ-PICK-003).
    WHY clear-query: a query typed for the old list would hide items in the new one.
    """
    text = header(KEYS, state).replace("\n", " | ")
    return f"reload({callback} emit)+change-header@{text}@+clear-query"


def editor_command(editor: str, node: Mapping[str, Any], came_from_id: str | None) -> list[str]:
    """Return the argument list that opens a node in the editor (REQ-PICK-005).

    WHY a list and an escaped pattern: nothing goes through a shell, and a quote in
    an ID cannot end the vim string early.

    Args:
        editor: The value of ``$EDITOR``, possibly with arguments.
        node: The node to open.
        came_from_id: The node whose links the user was looking at, or None.

    Returns:
        ``[editor..., "+<line>", file]``, plus a search for ``came_from_id`` for vim
        and nvim when the node is a code or test file.

    Raises:
        ValueError: ``editor`` is empty.

    implements: REQ-PICK-005@1
    implements: DES-PICK-003@1
    """
    words = shlex.split(editor)
    if not words:
        raise ValueError("EDITOR is empty")
    command = [*words, f"+{node['line']}"]
    if os.path.basename(words[0]) in _EDITORS_WITH_SEARCH and came_from_id and node["kind"] in _CODE_KINDS:
        pattern = "\\V" + came_from_id.replace("\\", "\\\\")
        command += ["-c", "let @/='" + pattern.replace("'", "''") + "'"]
    return [*command, node["file"]]
