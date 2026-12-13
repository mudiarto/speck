"""Tests for the unsorted-ids rule and speck-fmt.

implements: DES-FORMATTER
"""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import IMPLEMENTS, STORE_DESIGN, VERIFIES, MakeRepo, load
from speck.cli import EXIT_FAILURE, EXIT_OK, run_app
from speck.commands import fmt
from speck.config import Config
from speck.fmt import plan_format
from speck.rules import check

STORE = "src/app/store.py"


def unsorted(root: Path) -> list[tuple[str, int]]:
    """Return (path, line) of every unsorted-ids warning."""
    return [(f.source.path, f.source.line) for f in check(load(root)) if f.rule == "unsorted-ids"]


def run_fmt(capsys: pytest.CaptureFixture[str], root: Path, *arguments: str) -> tuple[int, str]:
    """Run speck-fmt on ``root`` and return (exit code, stdout)."""
    exit_code = run_app(fmt.app, ["--root", str(root), *arguments])
    return exit_code, capsys.readouterr().out


def test_tag_out_of_order_is_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-016.1@1
    root = make_repo({STORE: f'"""Store.\n\n{IMPLEMENTS}: REQ-A-002@1, REQ-A-001@1\n"""\n'})
    assert unsorted(root) == [(STORE, 3)]


def test_numbers_compare_as_numbers(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-016.2@1
    root = make_repo({STORE: f"# {IMPLEMENTS}: REQ-A-002@1, REQ-A-010@1, DES-STORE\n"})
    assert unsorted(root) == []


def test_kinds_mixed_in_a_tag_of_several_lines(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-016.3@1
    root = make_repo({STORE: f"x = 1\n# {IMPLEMENTS}: REQ-A-001@1, DES-STORE\n# {IMPLEMENTS}: ADR-0001\n"})
    assert unsorted(root) == [(STORE, 2)]


def test_front_matter_list_out_of_order(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-016.4@1
    design = STORE_DESIGN.replace("[REQ-TASK-001@1, REQ-TASK-007@4]", "[REQ-TASK-007@4, REQ-TASK-001@1]")
    root = make_repo({"speck/architecture/components/store.md": design})
    assert unsorted(root) == [("speck/architecture/components/store.md", 4)]


def test_same_reference_twice(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-016.5@1
    root = make_repo({"tests/test_store.py": f"# {VERIFIES}: REQ-A-001.1@1, REQ-A-001.1@1\n"})
    assert unsorted(root) == [("tests/test_store.py", 1)]


def test_dry_run_lists_and_writes_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.1@1
    text = f"# {IMPLEMENTS}: REQ-A-002@1, REQ-A-001@1\n"
    root = make_repo({STORE: text})
    exit_code, out = run_fmt(capsys, root)
    assert exit_code == EXIT_FAILURE and f"would format {STORE}" in out
    assert (root / STORE).read_text() == text


def test_write_sorts_a_tag(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.2@1
    root = make_repo(
        {STORE: f'def f():\n    """F.\n\n    {IMPLEMENTS}: REQ-A-002@1, DES-STORE, REQ-A-001@1\n    """\n'}
    )
    exit_code, out = run_fmt(capsys, root, "--write")
    assert exit_code == EXIT_OK and f"formatted {STORE}" in out
    assert (root / STORE).read_text().splitlines()[3] == f"    {IMPLEMENTS}: REQ-A-001@1, REQ-A-002@1, DES-STORE"
    assert unsorted(root) == []


def test_tag_on_several_lines_gets_one_kind_per_line(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-009.3@1
    root = make_repo({STORE: f"# {IMPLEMENTS}: REQ-A-001@1, DES-STORE\n# {IMPLEMENTS}: ADR-0001, REQ-A-002@1\nx = 1\n"})
    [write] = plan_format(load(root), Config(), lambda path: (root / path).read_text())
    assert write.content.splitlines() == [
        f"# {IMPLEMENTS}: REQ-A-001@1, REQ-A-002@1",
        f"# {IMPLEMENTS}: DES-STORE",
        f"# {IMPLEMENTS}: ADR-0001",
        "x = 1",
    ]


def test_long_tag_is_split_by_kind_and_length(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.4@1
    tag = f"{IMPLEMENTS}: REQ-A-003@1, DES-STORE, REQ-A-001@1, REQ-A-002@1"
    root = make_repo({"speck.toml": "[speck]\ntag_line_length = 40\n", STORE: f"{tag}\n"})
    run_fmt(capsys, root, "--write")
    lines = (root / STORE).read_text().splitlines()
    assert lines == [
        f"{IMPLEMENTS}: REQ-A-001@1, REQ-A-002@1",
        f"{IMPLEMENTS}: REQ-A-003@1",
        f"{IMPLEMENTS}: DES-STORE",
    ]
    assert all(len(line) <= 40 for line in lines)
    assert not [f for f in check(load(root)) if f.rule in ("unsorted-ids", "long-tag")]


def test_front_matter_list_sorted_in_place(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.5@1
    path = "speck/architecture/components/store.md"
    design = STORE_DESIGN.replace("[REQ-TASK-001@1, REQ-TASK-007@4]", "[REQ-TASK-007@4, REQ-TASK-001@1]  # note")
    root = make_repo({path: design})
    run_fmt(capsys, root, "--write")
    assert "satisfies: [REQ-TASK-001@1, REQ-TASK-007@4]  # note\n" in (root / path).read_text()


def test_block_list_items_are_reordered_whole(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.5@1
    path = "speck/decisions/adr-0001-x.md"
    adr = "---\nid: ADR-0001\nstatus: open\naffects:\n  - REQ-A-002  # later\n  - REQ-A-001\n---\n# X\n"
    root = make_repo({path: adr})
    run_fmt(capsys, root, "--write")
    assert "affects:\n  - REQ-A-001\n  - REQ-A-002  # later\n---" in (root / path).read_text()


def test_tag_line_with_prose_is_left_alone(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.6@1
    text = f"# {VERIFIES}: REQ-A-002.1@1, REQ-A-001.1@1 (edge case)\n"
    root = make_repo({"tests/test_store.py": text})
    exit_code, _out = run_fmt(capsys, root, "--write")
    assert exit_code == EXIT_OK and (root / "tests/test_store.py").read_text() == text


def test_formatting_twice_changes_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.3@1
    root = make_repo({"docs/a.md": "<!-- documents: REQ-A-002@1, ADR-0001 -->\n<!-- documents: REQ-A-001@1 -->\n"})
    run_fmt(capsys, root, "--write")
    assert (root / "docs/a.md").read_text().splitlines() == [
        "<!-- documents: REQ-A-001@1, REQ-A-002@1 -->",
        "<!-- documents: ADR-0001 -->",
    ]
    exit_code, out = run_fmt(capsys, root)
    assert exit_code == EXIT_OK and out == ""


CONVENTION = """
# Coding conventions

### CONV-CODE-001: Rule
`status: active` · `from: ADR-0012, ADR-0002` · `check: review`

The rule. An example in prose stays as written: `from: ADR-0012, ADR-0002`.
"""


def test_status_line_out_of_order(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-016.6@1
    root = make_repo({"speck/conventions/coding.md": CONVENTION})
    assert unsorted(root) == [("speck/conventions/coding.md", 4)]


def test_status_line_sorted_in_place(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.7@1
    root = make_repo({"speck/conventions/coding.md": CONVENTION})
    run_fmt(capsys, root, "--write")
    lines = (root / "speck/conventions/coding.md").read_text().splitlines()
    assert lines[3] == "`status: active` · `from: ADR-0002, ADR-0012` · `check: review`"
    assert lines[5].endswith("`from: ADR-0012, ADR-0002`.")


def test_field_bullet_sorted_in_place(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-009.7@1
    plan = "---\nid: TP-0001\n---\n# Plan\n\n### TP-0001.1: Case\n- covers: REQ-A-002.1, REQ-A-001.1  # both\n"
    root = make_repo({"speck/tests/tp-0001.md": plan})
    assert unsorted(root) == [("speck/tests/tp-0001.md", 7)]
    run_fmt(capsys, root, "--write")
    assert "- covers: REQ-A-001.1, REQ-A-002.1  # both\n" in (root / "speck/tests/tp-0001.md").read_text()
