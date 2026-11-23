---
id: CHG-2026-11-22-autonomous-build-loop
status: done
adds: [REQ-LOOP-001, REQ-LOOP-002, REQ-LOOP-003, REQ-LOOP-004, REQ-LOOP-005, REQ-LOOP-006, REQ-LOOP-007, REQ-LOOP-008, REQ-LOOP-009, REQ-LOOP-010, REQ-LOOP-011, GOAL-005]
modifies: [QUAL-003, REQ-PARSE-002, REQ-CHECK-006, REQ-CHECK-009]
removes: []
decisions: [ADR-0006, ADR-0007]
---
# Autonomous build loop

## Why

The skills assume a person in the session: `speck-change` waits for approval on
every spec diff, and an open question stops all work. The user wants an agent to
build the spec unattended and stop only for decisions that are theirs
(GOAL-005).

## What changes

- Each active requirement gets a derived state: blocked, stale, not designed,
  not built, not verified, or verified.
- Open ADRs and `NEEDS CLARIFICATION` markers block only the items they touch.
- New commands: `speck next` (the next work item), `speck questions` (the user's
  inbox), `speck accept` (draft to active), `speck status` (how far along) and
  `speck loop` (runs the agent per work item, with verify gates).
- `[loop]` settings in `speck.toml`.
- New skill `speck-loop` (one iteration); `speck-change` and `speck-design`
  follow the approval policy instead of always waiting.

- QUAL-003 (rev 2): besides appending, a command may make a deterministic edit its
  help names (a status, revision or checkbox, or front matter), never free text.

- Proposals while building: a scenario can be a `draft` on an active
  requirement; accepting it raises the requirement's `rev`. `covers: test-only`
  marks a test of an implementation detail, which is not a question.
- REQ-PARSE-002.3 turns TP-0001.3's spec gap into a promise.

## Out of scope

- Per-scenario test results (for example from JUnit XML): verify only needs the
  configured commands to pass.
- A reviewer pass by a second agent, and notifications when the loop blocks.
- Branches and pull requests: the agent commits; publishing stays with the user.

## Risks and open questions

- An unattended agent needs tool permissions set up beforehand; the README says how.
