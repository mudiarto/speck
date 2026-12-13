"""Tests for the spec graph and speck-graph.

implements: DES-GRAPH, DES-PROGRESS
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import IMPLEMENTS, STORE_DESIGN, TASK_SPEC, VERIFIES, MakeRepo, load
from speck.cli import EXIT_FAILURE, EXIT_OK, run_app
from speck.commands import graph as graph_command
from speck.graph import GROUP_OF, Graph, build_graph, graph_to_dict
from speck.progress import requirement_flags, requirement_states

VISION = "# Vision\n\n## Goals\n\n### GOAL-001: Never forget a chore\n`status: active`\n\nChores recur.\n"
SERVING_SPEC = TASK_SPEC.replace("capability: TASK\n", "capability: TASK\nserves: [GOAL-001]\n")
TAGGED_CODE = f"# {IMPLEMENTS}: REQ-TASK-001@1\n"
FILES = {
    "speck/product/vision.md": VISION,
    "speck/specs/tasks.md": SERVING_SPEC,
    "speck/architecture/components/store.md": STORE_DESIGN,
    "src/store.py": TAGGED_CODE,
    "tests/test_store.py": f"# {VERIFIES}: REQ-TASK-001.1@1\n",
}


def build(root: Path) -> Graph:
    """Build the graph of the repo at ``root`` the way speck-graph does."""
    repo = load(root)
    return build_graph(repo, requirement_states(repo), requirement_flags(repo))


def node(graph: Graph, node_id: str):
    """Return the node with this ID."""
    return next(n for n in graph.nodes if n.id == node_id)


def edges(graph: Graph) -> set[tuple[str, str, str]]:
    """Return the edges as plain tuples."""
    return {(e.source, e.target, e.relation) for e in graph.edges}


def test_items_and_files_become_nodes(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-001.1@1
    ids = {n.id for n in build(make_repo(FILES)).nodes}
    assert {"GOAL-001", "REQ-TASK-001", "src/store.py"} <= ids


def test_no_spec_folder_is_an_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-GRAPH-001.2@1
    assert run_app(graph_command.app, ["--json", "--root", str(tmp_path)]) == EXIT_FAILURE
    captured = capsys.readouterr()
    assert captured.out == "" and "no speck/ folder" in captured.err


def test_command_prints_one_json_object(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-GRAPH-001@1 through the command
    root = make_repo(FILES)
    assert run_app(graph_command.app, ["--json", "--root", str(root)]) == EXIT_OK
    document = json.loads(capsys.readouterr().out)
    assert set(document) == {"nodes", "edges"}


def test_item_node_fields(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-002.1@1
    found = node(build(make_repo(FILES)), "REQ-TASK-001")
    assert (found.kind, found.title, found.file) == ("requirement", "Add task", "speck/specs/tasks.md")
    assert found.line > 0


def test_code_file_node_is_at_its_first_tag(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-002.2@1
    files = {**FILES, "src/store.py": f"# header\n\n# {IMPLEMENTS}: REQ-TASK-001@1\n# {IMPLEMENTS}: REQ-TASK-007@4\n"}
    found = node(build(make_repo(files)), "src/store.py")
    assert (found.kind, found.title, found.line) == ("code", "src/store.py", 3)


def test_design_edge_and_code_edge(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-003.1@1
    # verifies: REQ-GRAPH-003.2@1
    found = edges(build(make_repo(FILES)))
    assert ("DES-STORE", "REQ-TASK-001", "satisfies") in found
    assert ("src/store.py", "REQ-TASK-001", "implements") in found


def test_dangling_target_is_dropped(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-003.3@1
    # verifies: DES-GRAPH-002@1
    design = STORE_DESIGN.replace("REQ-TASK-001@1", "REQ-GONE-001@1")
    graph = build(make_repo({**FILES, "speck/architecture/components/store.md": design}))
    assert all(e.target != "REQ-GONE-001" for e in graph.edges)


def test_groups_sort_in_layer_order(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-004.1@1
    graph = build(make_repo(FILES))
    groups = [node(graph, i).group for i in ("GOAL-001", "REQ-TASK-001", "DES-STORE")]
    assert groups == ["1-GOAL", "2-REQ", "3-DES"] and groups == sorted(groups)


def test_quality_sorts_after_code(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-004.2@1
    quality = "### QUAL-001: Fast\n`status: active` · `rev: 1`\n\nIt SHALL be fast.\n"
    graph = build(make_repo({**FILES, "speck/architecture/overview.md": f"# O\n\n{quality}"}))
    assert node(graph, "QUAL-001").group > node(graph, "src/store.py").group


def test_stale_and_unbuilt_requirement_lists_both(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-005.1@1
    design = STORE_DESIGN.replace("REQ-TASK-007@4", "REQ-TASK-007@3")
    found = node(build(make_repo({**FILES, "speck/architecture/components/store.md": design})), "REQ-TASK-007")
    assert found.state == "stale" and {"stale", "not-built"} <= set(found.flags)


def test_verified_requirement_has_no_flags(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-005.2@1
    code = f"# {IMPLEMENTS}: REQ-TASK-001@1, REQ-TASK-007@4\n"
    tests = f"# {VERIFIES}: REQ-TASK-001.1@1\n# {VERIFIES}: REQ-TASK-007.1@4\n# {VERIFIES}: REQ-TASK-007.2@4\n"
    files = {**FILES, "src/store.py": code, "tests/test_store.py": tests}
    found = node(build(make_repo(files)), "REQ-TASK-007")
    assert (found.state, found.flags) == ("verified", ())


def test_goal_has_no_state(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-005.3@1
    found = node(build(make_repo(FILES)), "GOAL-001")
    assert (found.state, found.flags) == (None, ())


def test_marker_and_open_decision_are_open_questions(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-006.1@1
    # verifies: REQ-GRAPH-006.2@1
    marked = SERVING_SPEC.replace(
        "The system SHALL store a task with a title.", "It SHALL store a title. [NEEDS CLARIFICATION: max length?]"
    )
    adr = "---\nid: ADR-0004\nstatus: open\n---\n# Which?\n"
    graph = build(make_repo({**FILES, "speck/specs/tasks.md": marked, "speck/decisions/adr-0004-which.md": adr}))
    assert node(graph, "REQ-TASK-001").open_question and node(graph, "ADR-0004").open_question
    assert not node(graph, "REQ-TASK-007").open_question


def test_same_spec_gives_the_same_document(make_repo: MakeRepo) -> None:
    # verifies: REQ-GRAPH-007.1@1
    # verifies: DES-GRAPH-001@1
    root = make_repo(FILES)
    assert json.dumps(graph_to_dict(build(root))) == json.dumps(graph_to_dict(build(root)))


def test_state_is_always_the_first_flag(make_repo: MakeRepo) -> None:
    # verifies: TP-0002.1@1
    repo = load(make_repo(FILES))
    states, flags = requirement_states(repo), requirement_flags(repo)
    assert all(states[i] == (flags[i][0] if flags[i] else "verified") for i in states)


def test_two_relations_make_two_edges(make_repo: MakeRepo) -> None:
    # verifies: TP-0002.2@1
    design = STORE_DESIGN.replace("---\n# Task store", "decisions: [REQ-TASK-001]\n---\n# Task store")
    found = edges(build(make_repo({**FILES, "speck/architecture/components/store.md": design})))
    assert {("DES-STORE", "REQ-TASK-001", "satisfies"), ("DES-STORE", "REQ-TASK-001", "decisions")} <= found


def test_file_tagged_twice_is_one_node(make_repo: MakeRepo) -> None:
    # verifies: TP-0002.3@1
    code = f"\n\n# {IMPLEMENTS}: REQ-TASK-001@1\n\n\n\n\n\n# {IMPLEMENTS}: REQ-TASK-007@4\n"
    graph = build(make_repo({**FILES, "src/store.py": code}))
    assert [n.id for n in graph.nodes].count("src/store.py") == 1
    assert {("src/store.py", "REQ-TASK-001", "implements"), ("src/store.py", "REQ-TASK-007", "implements")} <= edges(
        graph
    )


def test_test_files_are_kind_test(make_repo: MakeRepo) -> None:
    # verifies: TP-0002.4@1
    assert node(build(make_repo(FILES)), "tests/test_store.py").kind == "test"


def test_scenario_edge_ends_at_the_scenario(make_repo: MakeRepo) -> None:
    # verifies: TP-0002.5@1
    assert ("tests/test_store.py", "REQ-TASK-001.1", "verifies") in edges(build(make_repo(FILES)))


def test_groups_sort_as_text() -> None:
    # verifies: TP-0002.6@1
    assert sorted(set(GROUP_OF.values())) == [
        "1-GOAL",
        "2-REQ",
        "3-DES",
        "4-ADR",
        "5-TP",
        "6-CODE",
        "7-CONV",
        "8-QUAL",
        "9-CHG",
    ]


def test_capability_serves_reaches_each_requirement(make_repo: MakeRepo) -> None:
    # verifies: DES-GRAPH-003@1
    found = edges(build(make_repo(FILES)))
    assert {("REQ-TASK-001", "GOAL-001", "serves"), ("REQ-TASK-007", "GOAL-001", "serves")} <= found
