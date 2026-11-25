---
id: CHG-2026-11-25-rename-speck-pick-to-speck-browse
status: done      # draft | approved | in-progress | done | dropped
adds: []
modifies: [REQ-PICK-001, REQ-PICK-007, REQ-PICK-008]
removes: []
decisions: []
---
# Rename speck-pick to speck-browse

## Why

The command lets a person browse the spec graph; "pick" suggests choosing one
item and ending. `speck-browse` says what it does.

## What changes

- The command is `speck-browse` (console script and `bin/speck` recipe `browse`);
  its module is `src/speck/commands/browse.py`.
- REQ-PICK-001, -007 and -008 name the new command (rev 2).

## Out of scope

- IDs stay: `REQ-PICK-*`, `DES-pick` and the logic module `src/speck/pick.py`,
  because IDs are stable (ADR-0001) and other files pin them.
- No `speck-pick` alias: the command is two days old.
- The closed change `2026-11-24-add-spec-viewer-graph-and-picker` keeps its text.

## Risks and open questions

- Anyone with `speck-pick` in muscle memory or scripts must switch; `just install`
  removes the old console script.
