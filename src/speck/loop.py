"""The build loop: run the agent once per work item until the spec is done or needs the user.

Logic layer. Every effect (asking for work, running the agent or the verify
commands, marking a task, writing the journal) comes in through ``LoopPorts``, so
this module stays pure and is tested with plain functions (DES-loop, CONV-CODE-004).

implements: DES-loop, REQ-LOOP-008@1, REQ-LOOP-009@1, REQ-LOOP-010@1, REQ-LOOP-011@1
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass

from speck.config import LoopConfig
from speck.progress import DONE, TASK, WAITING, Task, WorkItem

# Loop outcomes. Only DONE is a success (QUAL-002: everything else exits 1).
OUTCOME_DONE = "done"
OUTCOME_BLOCKED = "blocked"
OUTCOME_STUCK = "stuck"
OUTCOME_LIMIT = "limit"

# WHY a tail and not the whole output: the agent needs the error, not pages of
# passing tests, and its context is the scarce resource (GOAL-003).
VERIFY_TAIL_LINES = 40


@dataclass(frozen=True)
class VerifyFailure:
    """The first verify command that failed, and the end of its output."""

    command: str
    exit_code: int
    output_tail: str


@dataclass(frozen=True)
class LoopPorts:
    """The effects the loop needs, as plain callables (DES-loop)."""

    next_work: Callable[[], WorkItem]
    run_agent: Callable[[str], int]
    run_verify: Callable[[], VerifyFailure | None]
    mark_stuck: Callable[[Task, str], None]
    journal: Callable[[dict[str, object]], None]
    report: Callable[[str], None] = lambda _message: None


@dataclass(frozen=True)
class LoopOutcome:
    status: str
    agent_runs: int
    last_work: WorkItem | None = None
    verify_failure: VerifyFailure | None = None


def tail(text: str, line_count: int = VERIFY_TAIL_LINES) -> str:
    """Last ``line_count`` lines of ``text``.

    >>> tail("a\\nb\\nc", 2)
    'b\\nc'
    """
    return "\n".join(text.splitlines()[-line_count:])


def agent_prompt(work: WorkItem, approve: str, failure: VerifyFailure | None) -> str:
    """The prompt for one agent run: the skill to use, the work item and the policy.

    implements: REQ-LOOP-008@1, REQ-LOOP-009@1
    """
    lines = [
        "Use the speck-loop skill. Do this one work item, then stop.",
        "",
        f"Work item: {work.describe()}",
        f"Approval policy: {approve}",
    ]
    if failure is not None:
        # WHY first: building on top of a red verify hides which step broke it (REQ-LOOP-009).
        lines += [
            "",
            f"Verify failed: `{failure.command}` exited {failure.exit_code}. Fix this first.",
            "```",
            failure.output_tail,
            "```",
        ]
    return "\n".join(lines) + "\n"


def run_loop(ports: LoopPorts, settings: LoopConfig) -> LoopOutcome:
    """Repeat: next work item, agent, verify, journal, until done, blocked or a limit.

    implements: REQ-LOOP-008@1, REQ-LOOP-009@1, REQ-LOOP-010@1, REQ-LOOP-011@1
    """
    attempts: Counter[tuple[str, ...]] = Counter()
    marked_keys: set[tuple[str, ...]] = set()
    failure: VerifyFailure | None = None
    agent_runs = 0
    work: WorkItem | None = None
    while True:
        work = ports.next_work()
        if work.kind == WAITING:
            return LoopOutcome(OUTCOME_BLOCKED, agent_runs, work)
        if work.kind == DONE and failure is None:
            failure = ports.run_verify()
            if failure is None:
                return LoopOutcome(OUTCOME_DONE, agent_runs, work)
        if agent_runs >= settings.max_iterations:
            return LoopOutcome(OUTCOME_LIMIT, agent_runs, work, failure)
        attempt_key = (*work.key, failure.command if failure else "")
        if attempts[attempt_key] >= settings.max_attempts:
            # WHY the marked_keys guard: if the marker could not be written, the
            # same task comes back, and the loop must stop rather than spin.
            if work.kind == TASK and work.task is not None and failure is None and attempt_key not in marked_keys:
                marked_keys.add(attempt_key)
                # WHY: a stuck task becomes a question and the loop moves on to
                # other work instead of burning attempts (REQ-LOOP-010).
                note = f"the build loop could not finish this task after {settings.max_attempts} attempts"
                ports.mark_stuck(work.task, note)
                ports.report(f"stuck, marked for the user: {work.describe()}")
                continue
            return LoopOutcome(OUTCOME_STUCK, agent_runs, work, failure)
        attempts[attempt_key] += 1
        prompt = agent_prompt(work, settings.approve, failure)
        ports.report(f"agent run {agent_runs + 1}: {work.describe()}")
        agent_exit = ports.run_agent(prompt)
        agent_runs += 1
        failure = ports.run_verify()
        ports.journal(
            {
                "run": agent_runs,
                "work": work.describe(),
                "agent_exit": agent_exit,
                "verify": "pass" if failure is None else f"fail: {failure.command}",
            }
        )
