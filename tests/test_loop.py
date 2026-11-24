"""Tests for the build loop: its logic with fake ports, and the speck-loop command with a fake agent.

implements: DES-loop
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import pytest

from conftest import TASK_SPEC, MakeRepo, load
from speck.cli import EXIT_FAILURE, EXIT_OK, run_app
from speck.commands import loop as loop_command
from speck.config import LoopConfig, parse_config
from speck.loop import OUTCOME_DONE, OUTCOME_LIMIT, LoopPorts, VerifyFailure, run_loop
from speck.progress import DONE, TASK, WorkItem, next_work
from test_progress import DRAFT_REQUIREMENT, built_repo, change

# A fake agent: ticks the first unchecked task, or closes the change when none is left.
TICKING_AGENT = textwrap.dedent(
    """
    import pathlib, re, sys
    tasks = pathlib.Path("speck/changes/2026-12-01-work/tasks.md")
    text = tasks.read_text()
    if "- [ ]" in text:
        tasks.write_text(text.replace("- [ ]", "- [x]", 1))
    else:
        proposal = tasks.with_name("proposal.md")
        proposal.write_text(proposal.read_text().replace("status: in-progress", "status: done"))
    """
)
IDLE_AGENT = "import sys\n"


def loop_repo(make_repo: MakeRepo, tasks: str, agent_source: str, **settings: object) -> Path:
    """Build a repo whose loop runs the fake agent source, with extra loop settings."""
    toml = "[loop]\n" + f'agent = ["{sys.executable}", "agent.py"]\nverify = ["true"]\n'
    toml += "".join(f"{key} = {json.dumps(value)}\n" for key, value in settings.items())
    return make_repo(built_repo(**change(tasks), **{"agent.py": agent_source, "speck.toml": toml}))


def run(capsys: pytest.CaptureFixture[str], *arguments: str) -> tuple[int, str, str]:
    """Run speck-loop with the arguments and return (exit code, stdout, stderr)."""
    exit_code = run_app(loop_command.app, list(arguments))
    captured = capsys.readouterr()
    return exit_code, captured.out, captured.err


def test_loop_settings_defaults() -> None:
    # verifies: REQ-LOOP-007.1@1
    settings = parse_config("[speck]\n").loop
    assert settings.agent == ("claude", "-p") and settings.verify == ("speck-check --strict",)
    assert (settings.max_iterations, settings.max_attempts, settings.approve) == (50, 3, "promises")


def test_loop_runs_until_done(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-008.1@1
    root = loop_repo(make_repo, "- [ ] one (REQ-TASK-001)\n- [ ] two (REQ-TASK-007)\n", TICKING_AGENT)
    exit_code, out, _err = run(capsys, "--root", str(root))
    assert exit_code == EXIT_OK and out.startswith("done after 3 agent run(s)")


def test_loop_stops_on_questions_without_running_the_agent(
    make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: REQ-LOOP-008.2@1
    root = loop_repo(make_repo, "- [x] done\n", TICKING_AGENT)
    (root / "speck/changes/2026-12-01-work/proposal.md").write_text("---\nid: CHG-2026-12-01-work\nstatus: done\n---\n")
    (root / "speck/specs/tasks.md").write_text(textwrap.dedent(TASK_SPEC).lstrip() + DRAFT_REQUIREMENT)
    exit_code, out, _err = run(capsys, "--root", str(root))
    assert exit_code == EXIT_FAILURE and out.startswith("blocked after 0 agent run(s)")
    assert not (root / ".speck/loop.jsonl").exists()


def test_loop_dry_run_runs_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-008.3@1
    root = loop_repo(make_repo, "- [ ] one (REQ-TASK-001)\n", TICKING_AGENT)
    before = (root / "speck/changes/2026-12-01-work/tasks.md").read_text()
    exit_code, out, _err = run(capsys, "--root", str(root), "--dry-run")
    assert exit_code == EXIT_OK and "one (REQ-TASK-001)" in out and "agent.py" in out
    assert (root / "speck/changes/2026-12-01-work/tasks.md").read_text() == before


def test_verify_failure_goes_into_the_next_prompt() -> None:
    # verifies: REQ-LOOP-009.1@1
    prompts: list[str] = []
    verify_results = [VerifyFailure("false", 1, "boom"), None, None]
    works = [WorkItem(TASK, "CHG-x", None, ("REQ-A-001",)), WorkItem(TASK, "CHG-x"), WorkItem(DONE)]
    ports = LoopPorts(
        next_work=lambda: works.pop(0),
        run_agent=lambda prompt: prompts.append(prompt) or 0,
        run_verify=lambda: verify_results.pop(0),
        mark_stuck=lambda task: None,
        journal=lambda record: None,
    )
    outcome = run_loop(ports, LoopConfig())
    assert outcome.status == OUTCOME_DONE
    assert "`false`" in prompts[1] and "boom" in prompts[1] and "Verify failed" not in prompts[0]


def test_iteration_limit_stops_the_loop() -> None:
    ports = LoopPorts(
        next_work=lambda: WorkItem(TASK, "CHG-x"),
        run_agent=lambda prompt: 0,
        run_verify=lambda: None,
        mark_stuck=lambda task: None,
        journal=lambda record: None,
    )
    outcome = run_loop(ports, LoopConfig(max_iterations=2, max_attempts=10))
    assert (outcome.status, outcome.agent_runs) == (OUTCOME_LIMIT, 2)


def test_stuck_task_becomes_a_question(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-010.1@1
    root = loop_repo(make_repo, "- [ ] one (REQ-TASK-001)\n", IDLE_AGENT, max_attempts=2)
    exit_code, out, _err = run(capsys, "--root", str(root))
    tasks = (root / "speck/changes/2026-12-01-work/tasks.md").read_text()
    assert exit_code == EXIT_FAILURE and out.startswith("blocked after 2 agent run(s)")
    proposal = (root / "speck/changes/2026-12-01-work/proposal.md").read_text()
    assert tasks == "- [ ] one (REQ-TASK-001)\n"  # WHY: speck never edits the task text (QUAL-003)
    assert 'stuck:\n  - "one (REQ-TASK-001)"\n---' in proposal
    assert next_work(load(root), lambda path: (root / path).read_text()).kind == "blocked"


def test_journal_has_one_line_per_agent_run(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-011.1@1
    root = loop_repo(make_repo, "- [ ] one (REQ-TASK-001)\n", TICKING_AGENT)
    run(capsys, "--root", str(root))
    records = [json.loads(line) for line in (root / ".speck/loop.jsonl").read_text().splitlines()]
    assert len(records) == 2 and "one (REQ-TASK-001)" in records[0]["work"] and records[1]["verify"] == "pass"
