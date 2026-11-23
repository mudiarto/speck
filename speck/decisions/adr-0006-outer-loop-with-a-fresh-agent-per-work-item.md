---
id: ADR-0006
status: accepted
date: 2026-11-22
area: tech
affects: [REQ-LOOP-008, REQ-LOOP-009, REQ-LOOP-010]
---
# Outer loop with a fresh agent per work item

## Context and problem

An agent should build the spec unattended until it needs the user. Something has
to keep it going, decide when to stop and survive a restart. Where does the loop
live?

## Decision drivers

- Small context per step (GOAL-003): an agent that starts cold with `speck context`
  is more predictable than one carrying a long, compacted conversation.
- Resume by running the same command again; all state in files and git.
- Hard limits: iterations, attempts per item, verify gates the agent cannot skip.

## Options

- A. An outer loop (`speck-loop`) that runs the agent once per work item, in a
  fresh session, and runs the verify commands itself. This is the "Ralph loop"
  pattern: a simple outer loop and all memory on disk.
- B. One long agent session kept going by a Claude Code `Stop` hook that returns
  `decision: "block"` while `speck-next` reports work.
- C. Claude Code's `/loop`, which re-runs a prompt on an interval.
- D. An attended "drive" session: the user's own Claude Code session runs the
  same steps as A, giving each work item to a fresh subagent, and asks the user
  the questions when the loop blocks. Remote Control lets the user follow it
  from a phone.

## Decision

Chosen: A, agreed with the user on 2026-11-22. A fresh session per item keeps each
step small and independent, so a wrong idea does not carry into later work, and
the runner (not the agent) decides when verify has passed. B's context grows and
gets compacted over a long run. C suits polling, not "work until done". A `Stop`
hook can still be added later as an extra guard inside one iteration.

Update 2026-11-23: D is added for attended runs (the `speck-loop` skill's drive
mode). It keeps A's fresh context per item through subagents, and the user can
answer questions as soon as the loop blocks. A stays for unattended runs. Both
use the same `speck next`, `speck questions` and verify commands.

## Consequences

- Good: stop and resume are free; each iteration is a plain process with an exit
  code, so it is testable with a fake agent.
- Good: the agent command is configurable (`[loop] agent`), so it is not tied to one tool.
- Bad: each item pays a session start-up cost.
- Bad: an unattended agent needs tool permissions set up in advance (for example a
  Claude Code allow list for `uv run`, `git` and `speck`).

## Confirmation

`tests/test_loop.py` runs `speck-loop` with a fake agent script (REQ-LOOP-008.1).

## Sources

- Claude Code hooks reference: https://code.claude.com/docs/en/hooks
- The Ralph loop: https://stevekinney.com/writing/the-ralph-loop
