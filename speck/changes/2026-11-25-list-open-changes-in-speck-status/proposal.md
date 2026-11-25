---
id: CHG-2026-11-25-list-open-changes-in-speck-status
status: draft         # draft | approved | in-progress | done | dropped
adds: [REQ-LOOP-006.2]
modifies: [REQ-LOOP-006]
removes: []
decisions: []
---
# List open changes in speck-status

## Why

`speck-status` says how many changes are open but not which ones, so the user
has to grep `speck/changes/` to find one that was never closed.

## What changes

- Below the counts, `speck-status` lists each open change, oldest first: its ID,
  status and title (REQ-LOOP-006 rev 2).
- `speck-status --json` adds an `open_changes` list with the same fields, next
  to `open_change_count`.

## Out of scope

- A separate `speck-changes` command, or filters by status.
- Showing task progress per change (for example 3/5 ticked).

## Risks and open questions

- Tools that parse the plain-text output line by line see extra lines; the JSON
  output only gains a key.
