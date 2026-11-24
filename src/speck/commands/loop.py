"""Build the spec unattended: run the agent once per work item until done or blocked.

Each pass asks speck-next for the work item, runs the agent from `[loop] agent`
in speck.toml with a prompt naming the item and the approval policy, then runs
the `[loop] verify` commands. A failed verify goes into the next prompt. A task
that fails `max_attempts` times is listed under `stuck:` in its change's front
matter. Run it again to resume; answer what is in speck-inbox first (speck-accept for drafts).

EXAMPLES
    speck-loop                       run until done or blocked
    speck-loop --dry-run             show the next work item and the agent command
    speck-loop --max-iterations 5    stop after five agent runs

IO CONTRACT
    stdout  the outcome: done, blocked, stuck or limit, then the inbox
            when blocked; JSON Lines with --json.
    stderr  progress, and the agent's own output.
    files   appends .speck/loop.jsonl; the agent edits and commits the repo.

EXIT CODES
    0  done: no work left and every verify command passed
    1  stopped: blocked on the inbox, stuck, or the iteration limit
    2  usage error
"""
# implements: REQ-LOOP-008@1, REQ-LOOP-009@1, REQ-LOOP-010@1, REQ-LOOP-011@1, REQ-LOOP-012@2, DES-loop, DES-cli

from __future__ import annotations

import json
import subprocess
from dataclasses import replace
from datetime import UTC, datetime
from typing import Annotated

from cyclopts import Parameter

from speck.cli import (
    EXIT_FAILURE,
    EXIT_OK,
    DryRunFlag,
    JsonFlag,
    Output,
    RootOption,
    Workspace,
    load_workspace,
    main_for,
    make_app,
)
from speck.config import INDEX_DIR
from speck.loop import OUTCOME_BLOCKED, OUTCOME_DONE, LoopPorts, VerifyFailure, agent_prompt, run_loop, tail
from speck.progress import DONE, WAITING, Task, WorkItem, inbox, next_work
from speck.scaffold import apply_writes, plan_mark_stuck

app = make_app("speck-loop", __doc__)

JOURNAL_FILE = "loop.jsonl"
EXIT_COMMAND_NOT_FOUND = 127
STDERR_FD = 2


def _ports(workspace: Workspace, output: Output) -> LoopPorts:
    """Wire the loop's effects to real processes, files and the repo on disk.

    The effects live here, in the interface layer, so the loop logic stays pure
    (CONV-CODE-004).

    Args:
        workspace: The repository parsed at the start of the run.
        output: Where progress and errors are printed.

    Returns:
        The LoopPorts that ``run_loop`` calls.

    implements: DES-loop
    """
    root = workspace.root
    settings = workspace.config.loop

    def fresh_next_work() -> WorkItem:
        """Re-parse the repo and return the next work item."""
        # WHY reload: the agent has changed the spec and the code since the last pass.
        current = load_workspace(str(root))
        return next_work(current.repo, current.read_text, current.config.loop.review)

    def run_agent(prompt: str) -> int:
        """Run the agent command with the prompt; return its exit code."""
        try:
            # WHY the agent's stdout goes to file descriptor 2 (stderr): speck's
            # stdout carries only its own results (CONV-CODE-003).
            return subprocess.run([*settings.agent, prompt], cwd=root, stdout=STDERR_FD, check=False).returncode
        except FileNotFoundError:
            output.error(f"agent command not found: {settings.agent[0]}")
            return EXIT_COMMAND_NOT_FOUND

    def run_verify() -> VerifyFailure | None:
        """Run each verify command; return the first failure, or None when all pass."""
        for command in settings.verify:
            completed = subprocess.run(command, shell=True, cwd=root, capture_output=True, text=True, check=False)
            if completed.returncode != 0:
                return VerifyFailure(command, completed.returncode, tail(completed.stdout + completed.stderr))
        return None

    def mark_stuck(task: Task) -> None:
        """List the task under ``stuck:`` in its change's front matter."""
        change = load_workspace(str(root)).repo.item(task.change_id)
        if change is not None:
            apply_writes(root, plan_mark_stuck(workspace.read_text, change, task))

    def journal(record: dict[str, object]) -> None:
        """Append one timestamped record to the loop journal."""
        journal_path = root / INDEX_DIR / JOURNAL_FILE
        journal_path.parent.mkdir(parents=True, exist_ok=True)
        stamped = {"time": datetime.now(UTC).isoformat(timespec="seconds"), **record}
        with journal_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(stamped) + "\n")

    return LoopPorts(fresh_next_work, run_agent, run_verify, mark_stuck, journal, output.note)


@app.default
def loop_command(
    *,
    max_iterations: Annotated[int | None, Parameter(help="Stop after this many agent runs.")] = None,
    dry_run: DryRunFlag = False,
    root: RootOption = ".",
    json_output: JsonFlag = False,
) -> int:
    """Run the build loop until the spec is done, blocked, stuck or at its limit.

    Args:
        max_iterations: Stop after this many agent runs.
        dry_run: Show the next work item and the agent command, run nothing.
        root: Repository root.
        json_output: Print JSON Lines.

    Returns:
        0 when done, 1 when the loop stopped early.

    implements: REQ-LOOP-008@1, REQ-LOOP-009@1, REQ-LOOP-010@1, REQ-LOOP-011@1, REQ-LOOP-012@2
    """
    output = Output("speck-loop", json_output)
    workspace = load_workspace(root)
    settings = workspace.config.loop
    if max_iterations is not None:
        settings = replace(settings, max_iterations=max_iterations)
    if dry_run:
        work = next_work(workspace.repo, workspace.read_text, settings.review)
        if work.kind in (WAITING, DONE):
            output.result(f"next: {work.describe()}\nwould run: nothing", work=work.describe(), dry_run=True)
            return EXIT_OK
        command = " ".join([*settings.agent, "<prompt>"])
        output.result(
            f"next: {work.describe()}\nwould run: {command}\n\n{agent_prompt(work, settings.approve, None)}",
            work=work.describe(),
            agent=list(settings.agent),
            dry_run=True,
        )
        return EXIT_OK
    outcome = run_loop(_ports(workspace, output), settings)
    last = outcome.last_work.describe() if outcome.last_work else ""
    failure = f"; verify failed: {outcome.verify_failure.command}" if outcome.verify_failure else ""
    output.result(
        f"{outcome.status} after {outcome.agent_runs} agent run(s): {last}{failure}",
        status=outcome.status,
        agent_runs=outcome.agent_runs,
        last_work=last,
        verify_failed=outcome.verify_failure.command if outcome.verify_failure else None,
    )
    if outcome.status == OUTCOME_BLOCKED:
        final = load_workspace(root)
        for entry in inbox(final.repo, final.read_text):
            output.result(f"  {entry.kind:<13} {entry.source}  {entry.text}", inbox_item=entry.text)
    return EXIT_OK if outcome.status == OUTCOME_DONE else EXIT_FAILURE


def main() -> None:
    """Console-script entry point.

    implements: REQ-LOOP-008@1
    """
    main_for(app)
