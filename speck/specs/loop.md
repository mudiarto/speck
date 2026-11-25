---
capability: LOOP
title: Build loop support
serves: [GOAL-005]
---
# Build loop support

## Purpose

Let a coding agent build the spec unattended, one work item at a time, and stop
only when the work needs the user's decision. speck picks the work, runs the
agent and the verify gates, and keeps the questions; it writes no code itself.

## Requirements

### REQ-LOOP-001: Requirement state
`status: active` · `rev: 1` · `priority: must`

speck SHALL derive one state for each active requirement: the first of
`blocked`, `stale`, `not-designed`, `not-built`, `not-verified` that applies,
otherwise `verified`.

#### REQ-LOOP-001.1: Verified
- GIVEN `REQ-TASK-001` satisfied by an active design pinned `@1`, implemented by `src/store.py`, and its only scenario verified by a test
- WHEN speck derives its state
- THEN the state is `verified`

#### REQ-LOOP-001.2: Designed but not built
- GIVEN `REQ-TASK-007` satisfied by an active design and implemented by no code
- WHEN speck derives its state
- THEN the state is `not-built`

#### REQ-LOOP-001.3: Stale pin
- GIVEN `REQ-TASK-007` at `rev: 4` and a test that verifies `REQ-TASK-007.1@3`
- WHEN speck derives its state
- THEN the state is `stale`

### REQ-LOOP-002: Questions block only what they touch
`status: active` · `rev: 1` · `priority: must`

speck SHALL treat as blocked each item named in the `affects` list of a decision
whose status is `open` or `proposed`, and each item whose section holds a
`NEEDS CLARIFICATION` marker; a block on a scenario blocks its requirement.

#### REQ-LOOP-002.1: Open decision
- GIVEN `ADR-0002` with `status: open` and `affects: [REQ-TASK-007]`
- WHEN speck derives requirement states
- THEN `REQ-TASK-007` is `blocked` and `REQ-TASK-001` is not

#### REQ-LOOP-002.2: Marker in a scenario
- GIVEN a `NEEDS CLARIFICATION` marker under `REQ-TASK-007.2`
- WHEN speck derives requirement states
- THEN `REQ-TASK-007` is `blocked`

### REQ-LOOP-003: The user's inbox
`status: active` · `rev: 3` · `priority: must`

WHEN the user runs `speck-inbox`, speck SHALL list every draft requirement,
scenario, quality, goal and convention, every change with status `draft`, every
other open change with its status, every decision with status `open` or
`proposed`, every accepted decision with `decided-by: agent` (ADR-0018), every
`NEEDS CLARIFICATION` marker, every stuck task of an open change and every test
case with `covers: none`, each with its location and the IDs it blocks.

#### REQ-LOOP-003.1: Drafts and open decisions
- GIVEN a draft `REQ-TASK-008` and an open `ADR-0002` that affects `REQ-TASK-007`
- WHEN the user runs `speck-inbox`
- THEN both are listed, and `ADR-0002` shows that it blocks `REQ-TASK-007`

#### REQ-LOOP-003.2: Decisions an agent made
- GIVEN `ADR-0005` with `status: accepted` and `decided-by: agent`, and `ADR-0004` with `status: accepted` and no `decided-by`
- WHEN the user runs `speck-inbox`
- THEN `ADR-0005` is listed as an agent decision that blocks nothing, and `ADR-0004` is not listed

#### REQ-LOOP-003.3: Change waiting for approval
- GIVEN `CHG-2026-11-25-late-completion` with `status: draft` and `CHG-2026-11-20-tags` with `status: approved`
- WHEN the user runs `speck-inbox`
- THEN `CHG-2026-11-25-late-completion` is listed as a change waiting for approval, and `CHG-2026-11-20-tags` is listed only as an open change, not as waiting for approval

#### REQ-LOOP-003.4: Open changes in flight
- GIVEN `CHG-2026-11-20-tags` with `status: in-progress` and `CHG-2026-11-10-search` with `status: done`
- WHEN the user runs `speck-inbox`
- THEN `CHG-2026-11-20-tags` is listed as an open change that is in progress and blocks nothing, and `CHG-2026-11-10-search` is not listed

#### REQ-LOOP-003.5: One block per entry
- GIVEN an open `ADR-0002` that affects `REQ-TASK-007`
- WHEN the user runs `speck-inbox`
- THEN the entry is a block of labelled lines in the order `kind`, `id`, `source`, `text`, `blocks`, with a divider line before each entry; with `--json` each entry is still one JSON line

### REQ-LOOP-004: Accept what waits on the user
`status: active` · `rev: 2` · `priority: must`

WHEN the user runs `speck-accept <ID>...`, speck SHALL change each named draft's
status line from `status: draft` to `status: active`, and for an accepted scenario
of an active requirement raise that requirement's `rev` by one; for each named
change with `status: draft` it SHALL set `status: approved`; for each named
decision with `decided-by: agent` it SHALL change that line to `decided-by: user`
(ADR-0018); and it SHALL change nothing else. IF any named ID is none of these,
THEN speck SHALL change no file and exit 1.

#### REQ-LOOP-004.1: Draft becomes active
- GIVEN `REQ-TASK-008` with `status: draft`
- WHEN the user runs `speck-accept REQ-TASK-008`
- THEN its status line reads `status: active` and the rest of the file is unchanged

#### REQ-LOOP-004.3: Draft scenario refines its requirement
- GIVEN `REQ-TASK-007` at `rev: 4` with a draft scenario `REQ-TASK-007.3`
- WHEN the user runs `speck-accept REQ-TASK-007.3`
- THEN `REQ-TASK-007.3` is active and `REQ-TASK-007` is at `rev: 5`

#### REQ-LOOP-004.4: Confirm an agent decision
- GIVEN `ADR-0005` with `status: accepted` and `decided-by: agent`
- WHEN the user runs `speck-accept ADR-0005`
- THEN its front matter reads `decided-by: user`, its status stays `accepted` and the rest of the file is unchanged

#### REQ-LOOP-004.5: Approve a change
- GIVEN `CHG-2026-11-25-late-completion` with `status: draft`
- WHEN the user runs `speck-accept CHG-2026-11-25-late-completion`
- THEN its `proposal.md` reads `status: approved` and the rest of the file is unchanged

#### REQ-LOOP-004.2: Not a draft
- GIVEN a draft `REQ-TASK-008` and an active `REQ-TASK-001`
- WHEN the user runs `speck-accept REQ-TASK-008 REQ-TASK-001`
- THEN no file changes and the exit code is 1

### REQ-LOOP-005: Next work item
`status: active` · `rev: 1` · `priority: must`

WHEN the user runs `speck-next`, speck SHALL report the first of these that
applies: the first unchecked, unblocked task in the oldest open change; an open
change with no unchecked task left, to close; the not-yet-verified, unblocked
requirements of the first capability that has any, to start a change for;
`blocked` while any question remains; otherwise `done`. A task is blocked when it
names a blocked or draft item, its line holds a `NEEDS CLARIFICATION` marker, or
its change lists it under `stuck:`.

#### REQ-LOOP-005.1: First unblocked task
- GIVEN an open change whose `tasks.md` has unchecked tasks naming `REQ-TASK-007` (blocked) and then `REQ-TASK-001`
- WHEN the user runs `speck-next`
- THEN the work item is the task that names `REQ-TASK-001`

#### REQ-LOOP-005.2: Start a change
- GIVEN no open change and `REQ-TASK-007` in state `not-built`
- WHEN the user runs `speck-next`
- THEN the work item is `start-change` for `REQ-TASK-007`

#### REQ-LOOP-005.3: Done
- GIVEN every active requirement `verified`, no open change and no question
- WHEN the user runs `speck-next`
- THEN the work item is `done`

#### REQ-LOOP-005.4: Only questions left
- GIVEN every active requirement `verified` and a draft `REQ-TASK-008`
- WHEN the user runs `speck-next`
- THEN the work item is `blocked`

### REQ-LOOP-006: Progress summary
`status: active` · `rev: 1` · `priority: should`

WHEN the user runs `speck-status`, speck SHALL print how many active
requirements are in each state, how many questions and open changes remain, and
whether the spec is complete: every active requirement verified, no question and
no open change.

#### REQ-LOOP-006.1: Counts
- GIVEN one `verified` and one `not-built` requirement and no question
- WHEN the user runs `speck-status`
- THEN it reports 1 verified, 1 not-built and `complete: no`

### REQ-LOOP-007: Loop settings
`status: active` · `rev: 1` · `priority: must`

speck SHALL read the loop settings from the `[loop]` table of `speck.toml`:
`agent` (the command that runs one work item), `verify` (shell commands that must
all pass), `max_iterations`, `max_attempts` and `approve` (the approval policy
named in the agent's prompt), and use defaults for missing keys.

#### REQ-LOOP-007.1: Defaults
- GIVEN a `speck.toml` without a `[loop]` table
- WHEN speck reads the loop settings
- THEN `agent` is `["claude", "-p"]`, `verify` is `["speck-check --strict"]`, `max_iterations` is 50, `max_attempts` is 3 and `approve` is `promises`

### REQ-LOOP-008: Run the loop
`status: active` · `rev: 1` · `priority: must`

WHEN the user runs `speck-loop`, speck SHALL repeat: take the next work item, run
the agent once with a prompt that names the item and the approval policy, then
run the verify commands; it SHALL stop with exit 0 when the work item is `done`
and verify passes, and with exit 1 when it is `blocked` or the iteration limit is
reached.

#### REQ-LOOP-008.1: Runs until done
- GIVEN an open change with two unchecked tasks and an agent that ticks one task per run
- WHEN the user runs `speck-loop`
- THEN the agent runs three times (two tasks, then closing the change) and the exit code is 0

#### REQ-LOOP-008.2: Stops on questions
- GIVEN only a draft `REQ-TASK-008` left
- WHEN the user runs `speck-loop`
- THEN the agent never runs, the output says `blocked` and the exit code is 1

#### REQ-LOOP-008.3: Dry run
- GIVEN an open change with an unchecked task
- WHEN the user runs `speck-loop --dry-run`
- THEN the output names the task and the agent command, and nothing runs

### REQ-LOOP-009: Verify failures go back to the agent
`status: active` · `rev: 1` · `priority: must`

IF a verify command fails, THEN speck SHALL include that command and the end of
its output in the next agent prompt, and ask the agent to fix it first.

#### REQ-LOOP-009.1: Failure in the prompt
- GIVEN a verify command `false` that prints `boom`
- WHEN the loop runs the agent after it failed
- THEN the prompt names `false` and contains `boom`

### REQ-LOOP-010: Stuck work becomes a question
`status: active` · `rev: 1` · `priority: must`

IF the same work item is still next after `max_attempts` agent runs, THEN speck
SHALL list that task's text under `stuck:` in its change's front matter and go on
with other work, or stop with exit 1 when the item is not a task.

#### REQ-LOOP-010.1: Task marked as stuck
- GIVEN an open change with one task and an agent that changes nothing
- WHEN the user runs `speck-loop` with `max_attempts` 2
- THEN the agent runs twice, the proposal's front matter lists the task under `stuck:`, `tasks.md` is unchanged, and the loop stops as `blocked`

### REQ-LOOP-011: Loop journal
`status: active` · `rev: 1` · `priority: should`

WHEN the loop runs the agent, speck SHALL append one JSON line to
`.speck/loop.jsonl` with the time, the work item, the agent's exit code and the
verify result.

#### REQ-LOOP-011.1: One line per run
- GIVEN a loop that runs the agent twice
- WHEN it finishes
- THEN `.speck/loop.jsonl` holds two lines, each naming its work item

### REQ-LOOP-012: Build only reviewed changes
`status: active` · `rev: 2` · `priority: should`

WHERE `[loop] review` names review gates, speck SHALL offer a `review` work item
for an open change, instead of its first task (gate `design`) or instead of
closing it (gate `code`), until the change folder holds that gate's report
(`review-<gate>.md`) with `verdict: passed`. The default is no gates, so
existing repos keep today's behaviour.

#### REQ-LOOP-012.1: Design not reviewed
- GIVEN `[loop] review = ["design"]` and an open change with unchecked tasks and no `review-design.md`
- WHEN the user runs `speck-next`
- THEN the work item is `review` for that change at gate `design`

#### REQ-LOOP-012.2: Design reviewed
- GIVEN `[loop] review = ["design"]` and an open change whose `review-design.md` has `verdict: passed`
- WHEN the user runs `speck-next`
- THEN the work item is the change's first unblocked task

#### REQ-LOOP-012.3: Code not reviewed
- GIVEN `[loop] review = ["code"]` and an open change with every task ticked and no `review-code.md`
- WHEN the user runs `speck-next`
- THEN the work item is `review` for that change at gate `code`, not `close-change`

#### REQ-LOOP-012.4: Review not passed
`status: active`

- GIVEN `[loop] review = ["design"]` and an open change whose `review-design.md` has `verdict: needs-answers`
- WHEN the user runs `speck-next`
- THEN the work item is `review` for that change at gate `design`

#### REQ-LOOP-012.5: No gates
`status: active`

- GIVEN a `speck.toml` without `[loop] review`, and an open change with unchecked tasks and no review report
- WHEN the user runs `speck-next`
- THEN the work item is the change's first unblocked task
