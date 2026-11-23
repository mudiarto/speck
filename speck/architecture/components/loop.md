---
id: DES-loop
status: active
satisfies: [REQ-LOOP-008@1, REQ-LOOP-009@1, REQ-LOOP-010@1, REQ-LOOP-011@1]
decisions: [ADR-0006, ADR-0007]
code: [src/speck/loop.py, src/speck/commands/loop.py]
---
# Build loop runner

## Responsibility

Runs the agent once per work item until the spec is done or needs the user. It
decides nothing about the code: `DES-progress` picks the work, the agent does it,
and the verify commands judge it.

## Interface

- `run_loop(ports, settings) -> LoopOutcome`. `ports` bundles the effects as plain
  callables, so the logic is testable without processes or files:
  `next_work() -> WorkItem`, `run_agent(prompt) -> int`,
  `run_verify() -> VerifyResult | None` (None when all pass),
  `mark_stuck(task)`, `journal(record)`.
- `agent_prompt(work, approve, failure) -> str`.
- `LoopOutcome`: `status` (`done`, `blocked`, `stuck`, `limit`, `verify-failed`),
  `iterations`, `last_work`.

## Behaviour

1. Ask for the next work item. `blocked`: stop. `done`: run verify; pass stops as
   `done`, failure becomes the next prompt's failure note (REQ-LOOP-009).
2. Count attempts per work item (its kind, change and task text). Past
   `max_attempts`: a task is listed under `stuck:` in its change's front matter and the loop goes on
   (REQ-LOOP-010); any other item stops the loop as `stuck`.
3. Run the agent with `agent_prompt`, then verify, then write one journal record
   (REQ-LOOP-011). Stop as `limit` after `max_iterations` agent runs.

WHY verify runs in the loop and not only in the agent: the agent may claim success;
the runner's own check is the gate it cannot skip (ADR-0006).

## Trade-offs and limits

- Attempts are counted per run, not stored: running `speck loop` again after the
  user has answered starts fresh, which is what the user wants then.
- The agent commits its own work; the loop never touches git.
