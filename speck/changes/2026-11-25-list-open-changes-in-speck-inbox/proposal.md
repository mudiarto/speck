---
id: CHG-2026-11-25-list-open-changes-in-speck-inbox
status: draft         # draft | approved | in-progress | done | dropped
adds: [REQ-LOOP-003.4]
modifies: [REQ-LOOP-003]
removes: []
decisions: []
---
# List open changes in speck-inbox

## Why

`speck-status` says how many changes are open but not which ones, so a change
that was never closed is hard to find. `speck-status` stays a summary of counts;
`speck-inbox` is where the user reads the details.

## What changes

- `speck-inbox` also lists every open change that is not a draft, with its
  status (approved, in-progress), as kind `open-change`. It blocks nothing
  (REQ-LOOP-003 rev 3).
- A draft change is still listed once, as waiting for approval.

## Out of scope

- Changes to `speck-status`: it keeps its counts.
- Task progress per change (for example 3/5 ticked) and "ready to close" hints.

## Risks and open questions

- The inbox's "waiting on you" count now includes changes in flight, which
  wait on the agent rather than the user. The kind column tells them apart.
