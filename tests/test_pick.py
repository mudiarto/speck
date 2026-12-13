"""Tests for the picker's lists, state, previews, editor command and tool checks.

implements: DES-PICK
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from speck.cli import EXIT_FAILURE, run_app
from speck.commands import browse as pick_command
from speck.pick import (
    GROUP,
    GROUPS,
    KEYS,
    NEIGHBORS,
    Key,
    State,
    View,
    bind_args,
    came_from,
    editor_command,
    fzf_action,
    go_home,
    go_left,
    go_right,
    header,
    lines_for,
    preview_for,
    state_from_dict,
    state_to_dict,
)


def n(node_id: str, group: str, title: str = "", kind: str = "requirement", **extra: object) -> dict[str, object]:
    """Build one graph node the way speck-graph writes it."""
    base = {
        "id": node_id, "kind": kind, "title": title or node_id, "group": group,
        "file": f"{node_id}.md", "line": 4, "state": None, "flags": [], "open_question": False,
    }  # fmt: skip
    return {**base, **extra}


def edge(source: str, target: str, relation: str = "serves") -> dict[str, str]:
    """Build one graph edge."""
    return {"source": source, "target": target, "relation": relation}


DOC = {
    "nodes": [
        n("GOAL-006", "1-GOAL", "Navigate the spec"),
        n("REQ-GRAPH-001", "2-REQ", "Graph document", state="stale", flags=["stale", "not-built"]),
        n("REQ-PICK-001", "2-REQ", "Start at the groups", open_question=True),
        n("DES-GRAPH", "3-DES", "Graph", kind="design"),
        n("src/store.py", "6-CODE", kind="code", file="src/store.py", line=3),
    ],
    "edges": [
        edge("REQ-GRAPH-001", "GOAL-006"),
        edge("REQ-PICK-001", "GOAL-006"),
        edge("DES-GRAPH", "REQ-GRAPH-001", "satisfies"),
        edge("src/store.py", "REQ-GRAPH-001", "implements"),
    ],
}


def test_groups_first_with_counts() -> None:
    # verifies: REQ-PICK-001.1@2
    assert lines_for(DOC, View())[:2] == ["1-GOAL\t1-GOAL (1)", "2-REQ\t2-REQ (2)"]


def test_a_group_lists_its_nodes_with_titles() -> None:
    # verifies: REQ-PICK-001.2@2
    state = go_right(DOC, State(), "2-REQ")
    assert state.view == View(GROUP, "2-REQ")
    assert [line.split("\t")[0] for line in lines_for(DOC, state.view)] == ["REQ-GRAPH-001", "REQ-PICK-001"]
    assert "Graph document" in lines_for(DOC, state.view)[0]


def test_neighbors_of_a_goal() -> None:
    # verifies: REQ-PICK-002.1@1
    ids = [line.split("\t")[0] for line in lines_for(DOC, View(NEIGHBORS, "GOAL-006"))]
    assert ids == ["REQ-GRAPH-001", "REQ-PICK-001"]


def test_neighbors_follow_links_both_ways_in_group_order() -> None:
    # verifies: REQ-PICK-002.2@1
    ids = [line.split("\t")[0] for line in lines_for(DOC, View(NEIGHBORS, "REQ-GRAPH-001"))]
    assert ids == ["GOAL-006", "DES-GRAPH", "src/store.py"]


def test_node_without_links_keeps_the_list_and_says_so() -> None:
    # verifies: REQ-PICK-002.3@1
    state = State(View(GROUP, "6-CODE"), (View(),))
    lonely = {"nodes": [*DOC["nodes"], n("REQ-LONE-001", "2-REQ")], "edges": DOC["edges"]}
    after = go_right(lonely, state, "REQ-LONE-001")
    assert after.view == state.view and "no links" in after.notice


def test_badges_show_flags_and_open_questions() -> None:
    # verifies: REQ-PICK-002@1 badges
    lines = lines_for(DOC, View(GROUP, "2-REQ"))
    assert "[stale,not-built]" in lines[0] and lines[1].endswith("?")


def test_back_goes_one_step() -> None:
    # verifies: REQ-PICK-003.1@1
    state = go_right(DOC, go_right(DOC, State(), "1-GOAL"), "GOAL-006")
    assert state.view == View(NEIGHBORS, "GOAL-006") and go_left(state).view == View(GROUP, "1-GOAL")


def test_ctrl_g_returns_to_the_groups_from_any_depth() -> None:
    # verifies: REQ-PICK-003.2@1
    deep = go_right(DOC, go_right(DOC, go_right(DOC, State(), "2-REQ"), "REQ-GRAPH-001"), "GOAL-006")
    assert go_home(deep) == State() and deep.view.kind == NEIGHBORS


def test_back_at_the_start_stays() -> None:
    # verifies: REQ-PICK-003.3@1
    assert go_left(State()).view == View(GROUPS)


def test_preview_is_a_tree_with_titles() -> None:
    # verifies: REQ-PICK-004.1@1
    lines = preview_for(DOC, "REQ-GRAPH-001").splitlines()
    assert lines[0].startswith("REQ-GRAPH-001  Graph document")
    assert lines[1:5] == ["1-GOAL", "  GOAL-006  Navigate the spec", "3-DES", "  DES-GRAPH  Graph"]


def test_preview_is_cut_to_the_width() -> None:
    # verifies: REQ-PICK-004.1@1 width
    assert all(len(line) <= 12 for line in preview_for(DOC, "REQ-GRAPH-001", 12).splitlines())


def test_editor_opens_a_requirement_at_its_line() -> None:
    # verifies: REQ-PICK-005.1@1
    assert editor_command("nvim", n("REQ-TASK-001", "2-REQ", file="speck/specs/task.md", line=12), None) == [
        "nvim", "+12", "speck/specs/task.md",
    ]  # fmt: skip


def test_nvim_searches_for_the_id_you_came_from() -> None:
    # verifies: REQ-PICK-005.2@1
    command = editor_command("nvim", DOC["nodes"][4], "REQ-TASK-001")
    assert command == ["nvim", "+3", "-c", "let @/='\\VREQ-TASK-001'", "src/store.py"]


def test_other_editors_get_no_search() -> None:
    # verifies: REQ-PICK-005.3@1
    assert editor_command("nano", DOC["nodes"][4], "REQ-TASK-001") == ["nano", "+3", "src/store.py"]


def test_came_from_is_the_neighbors_subject() -> None:
    # verifies: REQ-PICK-005.2@1 state
    assert came_from(State(View(NEIGHBORS, "REQ-TASK-001"))) == "REQ-TASK-001" and came_from(State()) is None


def test_header_names_every_key() -> None:
    # verifies: REQ-PICK-006.1@1
    text = header(KEYS)
    assert all(f"{key.fzf_key}: {key.label}" in text for key in KEYS)
    assert {"right", "left", "ctrl-g", "enter", "esc"} == {key.fzf_key for key in KEYS}


def test_one_table_moves_binding_and_header_together() -> None:
    # verifies: REQ-PICK-006.2@1
    # verifies: DES-PICK-001@1
    keys = tuple(Key("ctrl-o", key.label, key.action) if key.action == "left" else key for key in KEYS)
    binds = bind_args(keys, "cb")
    assert any(b.startswith("ctrl-o:") and "step left" in b for b in binds) and "ctrl-o: back" in header(keys)


def test_missing_fzf_is_an_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: REQ-PICK-007.1@2
    # verifies: TP-0002.11@1
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.delenv("EDITOR", raising=False)
    assert run_app(pick_command.app, []) == EXIT_FAILURE
    captured = capsys.readouterr()
    assert captured.out == "" and "fzf" in captured.err


def test_missing_editor_is_an_error(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: REQ-PICK-007.2@2
    fake = tmp_path / "fzf"
    fake.write_text("#!/bin/sh\n")
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.delenv("EDITOR", raising=False)
    assert run_app(pick_command.app, []) == EXIT_FAILURE
    assert "EDITOR is not set" in capsys.readouterr().err


def test_a_new_node_in_the_graph_shows_up_unchanged() -> None:
    # verifies: REQ-PICK-008.1@2
    doc = {"nodes": [*DOC["nodes"], n("GOAL-099", "1-GOAL", "Extra")], "edges": DOC["edges"]}
    assert "GOAL-099" in "".join(lines_for(doc, View(GROUP, "1-GOAL")))


def test_tab_in_a_title_does_not_split_the_line() -> None:
    # verifies: TP-0002.7@1
    doc = {"nodes": [n("GOAL-001", "1-GOAL", "Add\ta task")], "edges": []}
    assert lines_for(doc, View(GROUP, "1-GOAL"))[0].count("\t") == 1


def test_hostile_id_cannot_end_the_vim_string() -> None:
    # verifies: DES-PICK-003@1
    # verifies: TP-0002.8@1
    command = editor_command("nvim", DOC["nodes"][4], "X'; !rm -rf ~; '")
    assert isinstance(command, list) and command[3] == "let @/='\\VX''; !rm -rf ~; '''"


def test_editor_with_arguments_is_split_into_words() -> None:
    # verifies: TP-0002.9@1
    assert editor_command("nvim -u NONE", DOC["nodes"][4], None)[:3] == ["nvim", "-u", "NONE"]


def test_state_survives_the_temp_file() -> None:
    state = go_right(DOC, go_right(DOC, State(), "1-GOAL"), "GOAL-006")
    assert state_from_dict(state_to_dict(state)) == state


def test_empty_graph_exits_with_a_message(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: TP-0002.10@1
    assert lines_for({"nodes": [], "edges": []}, View()) == []
    (tmp_path / "speck").mkdir()
    fake = tmp_path / "bin" / "fzf"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\n")
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake.parent}:{os.environ['PATH']}")
    monkeypatch.setenv("EDITOR", "nvim")
    assert run_app(pick_command.app, ["--root", str(tmp_path)]) == EXIT_FAILURE
    assert "no items" in capsys.readouterr().err


def test_fzf_gets_header_bindings_and_lines(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # verifies: REQ-PICK-006@1 end to end with a fake fzf
    root = tmp_path / "repo"
    (root / "speck").mkdir(parents=True)
    (root / "speck" / "vision.md").write_text("# V\n\n### GOAL-001: Goal\n`status: active`\n\nText.\n")
    record = tmp_path / "record"
    fake = tmp_path / "bin" / "fzf"
    fake.parent.mkdir()
    fake.write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > {record}\ncat >> {record}\n')
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake.parent}:{os.environ['PATH']}")
    monkeypatch.setenv("EDITOR", "nvim")
    assert run_app(pick_command.app, ["--root", str(root)]) == 0
    text = record.read_text()
    assert "right: open links" in text and "--bind" in text and "1-GOAL (1)" in text


def test_edit_replaces_itself_with_the_editor(tmp_path: Path) -> None:
    # verifies: REQ-PICK-005.1@1 through the command
    (tmp_path / "graph.json").write_text(json.dumps({"nodes": [DOC["nodes"][0]], "edges": []}))
    (tmp_path / "state.json").write_text(json.dumps(state_to_dict(State())))
    env = {**os.environ, "SPECK_PICK_DIR": str(tmp_path), "EDITOR": "echo"}
    done = subprocess.run(
        [sys.executable, "-m", "speck.commands.browse", "edit", "GOAL-006"],
        check=False,
        env=env,
        capture_output=True,
        text=True,
    )
    assert done.stdout.split() == ["+4", "GOAL-006.md"]


def test_later_moves_read_the_saved_graph(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: DES-PICK-002@1
    (tmp_path / "graph.json").write_text(json.dumps(DOC))
    (tmp_path / "state.json").write_text(json.dumps(state_to_dict(State())))
    monkeypatch.setenv("SPECK_PICK_DIR", str(tmp_path))
    monkeypatch.setattr(pick_command, "load_graph_doc", lambda _root: pytest.fail("graph rebuilt"))
    assert pick_command.step("right", "1-GOAL") == 0 and pick_command.emit() == 0
    assert "GOAL-006" in capsys.readouterr().out


def test_enter_on_a_group_opens_it_and_on_a_node_edits(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: REQ-PICK-005.1@1 enter on a group
    (tmp_path / "graph.json").write_text(json.dumps(DOC))
    (tmp_path / "state.json").write_text(json.dumps(state_to_dict(State())))
    monkeypatch.setenv("SPECK_PICK_DIR", str(tmp_path))
    assert pick_command.step("edit", "1-GOAL") == 0
    assert "reload(" in capsys.readouterr().out
    assert pick_command.step("edit", "GOAL-006") == 0
    assert "execute(" in capsys.readouterr().out  # verifies: DES-PICK-004@1


def test_a_move_clears_the_typed_query() -> None:
    # verifies: REQ-PICK-003.1@1 a typed query must not hide items of the next list
    assert fzf_action("cb", State()).endswith("+clear-query")
