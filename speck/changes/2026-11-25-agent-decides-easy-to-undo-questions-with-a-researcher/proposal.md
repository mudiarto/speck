---
id: CHG-2026-11-25-agent-decides-easy-to-undo-questions-with-a-researcher
status: draft         # draft | approved | in-progress | done | dropped
adds: [REQ-LOOP-003.2, REQ-LOOP-003.3, REQ-LOOP-004.4, REQ-LOOP-004.5]
modifies: [REQ-LOOP-003, REQ-LOOP-004]
removes: []
decisions: [ADR-0018]
---
# Agent decides easy-to-undo questions with a researcher

## Why

Every real choice waits for the user and blocks the work it affects, even when
it is cheap to change later. The user wants to decide only what is expensive to
get wrong: architecture, data formats, migrations. And a draft change waiting
for approval does not show in `speck-inbox`, so the user cannot see it there.

## What changes

- New subagent `speck-researcher` (opus): researches an open ADR's options and
  long-term effects, recommends one, and rates it easy or hard to undo against
  the checklist in ADR-0018. Easy: it decides (`status: accepted`,
  `decided-by: agent`). Hard, or in doubt: it stays `open` for the user.
- `speck-inbox` lists agent decisions until the user confirms them; they block
  nothing (REQ-LOOP-003 rev 2).
- `speck-accept ADR-NNNN` confirms an agent decision by setting
  `decided-by: user` (REQ-LOOP-004 rev 2). To overturn one, the user edits or
  supersedes the ADR as today.
- `speck-inbox` lists changes with `status: draft` as waiting for approval, and
  `speck-accept CHG-...` approves one (`status: approved`), so a change is
  reviewed and approved with speck, not by telling the agent in chat.
- `speck-architect`, `speck-loop` and `speck-change` send real choices to the
  researcher before asking the user.

## Out of scope

- A `speck-check` rule that an agent decision has a `## Reversibility` section
  (review checks it for now).
- A setting to turn agent decisions off: `approve = "all-spec-changes"` already
  keeps every question open.

## Risks and open questions

- The agent may rate a hard question as easy. Limits: the checklist, "when in
  doubt, hard", and the inbox entry until confirmed.
