"""Tests for command wiring: streams, JSON output, exit codes.

implements: DES-CLI
"""

from __future__ import annotations

import json

import pytest
from cyclopts import App

from conftest import TASK_SPEC, MakeRepo
from speck.cli import EXIT_FAILURE, EXIT_OK, EXIT_USAGE, run_app
from speck.commands import check, index, new, trace
from speck.config import FORMAT

CURRENT_TOML = f'[speck]\nformat = "{FORMAT}"\n'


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
    root = make_repo({"speck.toml": CURRENT_TOML, "speck/specs/tasks.md": TASK_SPEC})
    _exit_code, out, _err = run(capsys, check.app, "--root", str(root), "--json")
    records = [json.loads(line) for line in out.splitlines()]
    assert records and all({"level", "rule", "source", "message"} <= record.keys() for record in records)


def test_exit_codes(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: QUAL-002@1
    root = make_repo({"speck.toml": CURRENT_TOML, "speck/specs/tasks.md": "### REQ-TASK-001: Bare\n"})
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


def check_records(capsys: pytest.CaptureFixture[str], root: object) -> list[dict[str, str]]:
    """Run ``speck-check --json`` on ``root`` and return its findings."""
    _exit_code, out, _err = run(capsys, check.app, "--root", str(root), "--json")
    return [json.loads(line) for line in out.splitlines()]


def test_older_format_is_the_only_finding(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHECK-014.1@1
    design = "---\nid: DES-store\nstatus: active\n---\n# Store\n\n### DES-store.R1: Keep tasks\n"
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "speck/architecture/components/store.md": design})
    records = check_records(capsys, root)
    assert [(record["level"], record["rule"]) for record in records] == [("error", "format-outdated")]
    assert all(word in records[0]["message"] for word in ("0.1", FORMAT, "speck-migrate"))


def test_newer_format_asks_for_newer_speck(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHECK-014.2@1
    root = make_repo({"speck.toml": '[speck]\nformat = "9.0"\n', "speck/specs/tasks.md": TASK_SPEC})
    assert [record["rule"] for record in check_records(capsys, root)] == ["format-newer"]


def test_format_versions_compare_as_numbers(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-CHECK-014.3@1
    root = make_repo({"speck.toml": '[speck]\nformat = "0.10"\n', "speck/specs/tasks.md": TASK_SPEC})
    assert [record["rule"] for record in check_records(capsys, root)] == ["format-newer"]
