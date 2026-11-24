"""Tests for command wiring: streams, JSON output, exit codes.

implements: DES-cli
"""

from __future__ import annotations

import json

import pytest
from cyclopts import App

from conftest import TASK_SPEC, MakeRepo
from speck.cli import EXIT_FAILURE, EXIT_OK, EXIT_USAGE, run_app
from speck.commands import check, index, new, trace


def run(capsys: pytest.CaptureFixture[str], app: App, *arguments: str) -> tuple[int, str, str]:
    """Run ``app`` with the arguments and return (exit code, stdout, stderr)."""
    exit_code = run_app(app, list(arguments))
    captured = capsys.readouterr()
    return exit_code, captured.out, captured.err


def test_unknown_id_is_an_error(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-TRACE-001.2@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    exit_code, out, err = run(capsys, trace.app, "REQ-NOPE-001", "--root", str(root))
    assert (exit_code, out) == (EXIT_FAILURE, "") and "REQ-NOPE-001" in err


def test_index_dry_run_writes_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-PARSE-006.1@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    exit_code, out, _err = run(capsys, index.app, "--root", str(root), "--dry-run")
    assert exit_code == EXIT_OK and "would write" in out and not (root / ".speck").exists()


def test_json_output_is_json_lines(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: QUAL-001@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    _exit_code, out, _err = run(capsys, check.app, "--root", str(root), "--json")
    records = [json.loads(line) for line in out.splitlines()]
    assert records and all({"level", "rule", "source", "message"} <= record.keys() for record in records)


def test_exit_codes(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: QUAL-002@1
    root = make_repo({"speck/specs/tasks.md": "### REQ-TASK-001: Bare\n"})
    assert run(capsys, check.app, "--root", str(root))[0] == EXIT_FAILURE
    assert run(capsys, check.app, "--no-such-option")[0] == EXIT_USAGE


def test_dry_run_writes_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: QUAL-003@2
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    before = (root / "speck/specs/tasks.md").read_text()
    exit_code, out, _err = run(capsys, new.app, "req", "TASK", "New thing", "--root", str(root), "--dry-run")
    assert exit_code == EXIT_OK and "would append" in out
    assert (root / "speck/specs/tasks.md").read_text() == before


def test_help_json_describes_command(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code, out, _err = run(capsys, check.app, "--help", "--json")
    description = json.loads(out)
    assert exit_code == EXIT_OK and description["name"] == "speck-check"
    assert any("--strict" in parameter["names"] for parameter in description["parameters"])
