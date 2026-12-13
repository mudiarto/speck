"""Tests for trace, context, matrix and impact.

implements: DES-QUERIES
"""

from __future__ import annotations

from conftest import IMPLEMENTS, STORE_DESIGN, TASK_SPEC, VERIFIES, MakeRepo, load
from speck.config import Config
from speck.queries import context, impact, matrix, trace

CHANGE = """
---
id: CHG-LATE-20261210
status: in-progress
modifies: [REQ-TASK-007]
---
# Late completion
"""


def test_trace_lists_design_and_test(make_repo: MakeRepo) -> None:
    # verifies: REQ-TRACE-001.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            "speck/architecture/components/store.md": STORE_DESIGN,
            "tests/test_store.py": f"# {VERIFIES}: REQ-TASK-007.2@4\n",
        }
    )
    result = trace(load(root), "REQ-TASK-007")
    assert result is not None
    incoming = {link.source_id or link.source.path for link in result.incoming}
    assert {"DES-STORE", "tests/test_store.py"} <= incoming


def test_context_holds_only_the_requirement_section(make_repo: MakeRepo) -> None:
    # verifies: REQ-TRACE-002.1@2
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    markdown = context(load(root), ["REQ-TASK-007"], lambda path: (root / path).read_text())
    assert "REQ-TASK-007.2" in markdown and "REQ-TASK-001" not in markdown


def test_context_includes_goal_of_capability(make_repo: MakeRepo) -> None:
    # verifies: REQ-TRACE-002.2@2
    spec = TASK_SPEC.replace("capability: TASK\n", "capability: TASK\nserves: [GOAL-001]\n")
    vision = "# Vision\n\n## Goals\n\n### GOAL-001: Never forget a chore\n`status: active`\n\nChores recur.\n"
    root = make_repo({"speck/specs/tasks.md": spec, "speck/product/vision.md": vision})
    markdown = context(load(root), ["REQ-TASK-007"], lambda path: (root / path).read_text())
    assert "related GOAL-001" in markdown and "Chores recur." in markdown


def test_matrix_row_counts(make_repo: MakeRepo) -> None:
    # verifies: REQ-TRACE-003.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            "speck/architecture/components/store.md": STORE_DESIGN,
            "tests/test_a.py": f"# {VERIFIES}: REQ-TASK-007.1@4\n",
            "tests/test_b.py": f"# {VERIFIES}: REQ-TASK-007.2@4\n",
        }
    )
    row = next(row for row in matrix(load(root)) if row.id == "REQ-TASK-007")
    assert (row.designs, row.tests) == (["DES-STORE"], ["tests/test_a.py", "tests/test_b.py"])


def test_impact_lists_stale_test(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-001.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            "speck/changes/2026-12-10-late/proposal.md": CHANGE,
            "tests/test_store.py": f"# {VERIFIES}: REQ-TASK-007.2@3\n",
        }
    )
    entries = impact(load(root), "CHG-LATE-20261210", Config())
    assert entries is not None
    assert [(entry.path, entry.reason) for entry in entries] == [("tests/test_store.py", "stale-pin")]


def test_impact_is_ordered_inside_out(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-002.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            "speck/changes/2026-12-10-late/proposal.md": CHANGE,
            "src/app/cli.py": f"# {IMPLEMENTS}: REQ-TASK-007@3\n",
            "src/app/model.py": f"# {IMPLEMENTS}: REQ-TASK-007@3\n",
        }
    )
    config = Config(layers={"data": ("src/app/model.py",), "interface": ("src/app/cli.py",)})
    entries = impact(load(root), "CHG-LATE-20261210", config)
    assert entries is not None
    assert [entry.path for entry in entries] == ["src/app/model.py", "src/app/cli.py"]


def test_impact_lists_doc_pages_after_tests(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-008.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            "speck/changes/2026-12-10-late/proposal.md": CHANGE,
            "docs/tasks.md": "<!-- documents: REQ-TASK-007@3 -->\n",
            "tests/test_store.py": f"# {VERIFIES}: REQ-TASK-007.2@3\n",
        }
    )
    entries = impact(load(root), "CHG-LATE-20261210", Config())
    assert entries is not None
    assert [(entry.path, entry.layer) for entry in entries] == [
        ("tests/test_store.py", "test"),
        ("docs/tasks.md", "doc"),
    ]
