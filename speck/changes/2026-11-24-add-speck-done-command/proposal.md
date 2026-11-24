---
id: CHG-2026-11-24-add-speck-done-command
status: done   # draft | approved | in-progress | done | dropped
adds: [REQ-CHANGE-007]
modifies: []
removes: []
decisions: []
---
# Add speck-done command

## Why

`speck done` is only a shell recipe in `bin/speck`. It has no Python entry point,
no requirement and no test, and it never sets the status: a person edits
`status:` by hand. An unattended `speck-loop` agent may not have `bin/speck` on
its PATH.

## What changes

- New command `speck-done CHG-...`: refuses while the change's impact list is not
  empty or `speck-check --strict` fails, otherwise sets `status: done` in the
  change's `proposal.md` and changes nothing else (REQ-CHANGE-007).
- The `done` recipe in `bin/speck` calls `speck-done "$@"`.
- The speck-loop (`close-change`) and speck-change (section 5) skills drop the
  manual "set status: done" step.

## Out of scope

- Ticking the change's tasks in `tasks.md` (people and agents wrote that text).
- Reopening a done change.

## Risks and open questions

- QUAL-003 allows a status edit only if the help names it and `--dry-run` exists;
  both are built in.
