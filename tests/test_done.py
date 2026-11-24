"""Tests for speck-done and plan_close_change.

implements: DES-cli, DES-scaffold
"""

from __future__ import annotations

import pytest

from conftest import TASK_SPEC, VERIFIES, MakeRepo, load
from speck.cli import EXIT_FAILURE, EXIT_OK, run_app
from speck.commands import done
from speck.scaffold import plan_close_change

CHANGE_ID = "CHG-2026-12-10-late"
PROPOSAL_PATH = "speck/changes/2026-12-10-late/proposal.md"
# WHY a trailing comment and a body line: the edit must keep both byte for byte (REQ-CHANGE-007.3).
PROPOSAL = """
---
id: CHG-2026-12-10-late
status: in-progress   # draft | approved | in-progress | done | dropped
adds: []
modifies: []
removes: []
---
# Late completion

status: in-progress stays in this body line.
"""
STALE_PROPOSAL = PROPOSAL.replace("modifies: []", "modifies: [REQ-TASK-007]")


def run(capsys: pytest.CaptureFixture[str], root: object, *arguments: str) -> tuple[int, str, str]:
    """Run speck-done on ``root`` and return (exit code, stdout, stderr)."""
    exit_code = run_app(done.app, [CHANGE_ID, "--root", str(root), *arguments])
    captured = capsys.readouterr()
    return exit_code, captured.out, captured.err


def test_stale_items_block_closing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            PROPOSAL_PATH: STALE_PROPOSAL,
            "tests/test_store.py": f"# {VERIFIES}: REQ-TASK-007.2@3\n",
        }
    )
    before = (root / PROPOSAL_PATH).read_text()
    exit_code, out, _err = run(capsys, root)
    assert exit_code == EXIT_FAILURE and "tests/test_store.py" in out
    assert (root / PROPOSAL_PATH).read_text() == before


def test_failed_strict_check_blocks_closing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.2@1
    root = make_repo({"speck/specs/tasks.md": "### REQ-TASK-001: Bare\n", PROPOSAL_PATH: PROPOSAL})
    before = (root / PROPOSAL_PATH).read_text()
    exit_code, out, _err = run(capsys, root)
    assert exit_code == EXIT_FAILURE and "REQ-TASK-001" in out
    assert (root / PROPOSAL_PATH).read_text() == before


def test_only_the_status_value_changes(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.3@1
    root = make_repo({PROPOSAL_PATH: PROPOSAL})
    before = (root / PROPOSAL_PATH).read_text().splitlines(keepends=True)
    exit_code, _out, err = run(capsys, root)
    after = (root / PROPOSAL_PATH).read_text().splitlines(keepends=True)
    assert exit_code == EXIT_OK, err
    changed = [(old, new) for old, new in zip(before, after, strict=True) if old != new]
    assert changed == [
        (
            "status: in-progress   # draft | approved | in-progress | done | dropped\n",
            "status: done   # draft | approved | in-progress | done | dropped\n",
        )
    ]


def test_already_done_is_an_error(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.4@1
    done_proposal = PROPOSAL.replace("status: in-progress", "status: done")
    root = make_repo({PROPOSAL_PATH: done_proposal})
    exit_code, _out, err = run(capsys, root)
    assert exit_code == EXIT_FAILURE and "already done" in err
    assert (root / PROPOSAL_PATH).read_text() == done_proposal.lstrip("\n")


def test_unknown_change_is_an_error(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.5@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    exit_code, _out, err = run(capsys, root)
    assert exit_code == EXIT_FAILURE and f"no such change: {CHANGE_ID}" in err


def test_missing_proposal_is_an_error(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.6@1
    root = make_repo({"speck/changes/2026-12-10-late/tasks.md": "# Tasks\n"})
    exit_code, _out, err = run(capsys, root)
    assert exit_code == EXIT_FAILURE and "proposal.md" in err and "no such change" not in err


def test_dry_run_writes_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHANGE-007.7@1
    root = make_repo({PROPOSAL_PATH: PROPOSAL})
    before = (root / PROPOSAL_PATH).read_text()
    exit_code, out, _err = run(capsys, root, "--dry-run")
    assert exit_code == EXIT_OK and "would set status: done" in out
    assert (root / PROPOSAL_PATH).read_text() == before


def test_plan_without_status_line_is_refused(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-007.3@1
    root = make_repo(
        {
            PROPOSAL_PATH: PROPOSAL.replace(
                "status: in-progress   # draft | approved | in-progress | done | dropped\n", ""
            )
        }
    )
    change = load(root).item(CHANGE_ID)
    assert change is not None
    writes, refusal = plan_close_change(lambda path: (root / path).read_text(), change)
    assert writes == [] and refusal is not None and "status" in refusal
