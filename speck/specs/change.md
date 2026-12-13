---
capability: CHANGE
title: Changes and scaffolding
serves: [GOAL-004]
---
# Changes and scaffolding

## Purpose

Turn a changed requirement into an explicit to-do list, and create new items
with correct IDs so nobody numbers things by hand.

## Requirements

### REQ-CHANGE-001: Impact of a change
`status: active` · `rev: 1` · `priority: must`

WHEN the user runs `speck-impact <CHG-ID>`, speck SHALL list every link to an ID
that the change modifies or removes, from a design, code or test file, whose pin
is older than the target's current revision, that has no pin, or that points at
a removed item.

#### REQ-CHANGE-001.1: Modified requirement
- GIVEN a change with `modifies: [REQ-TASK-007]`, `REQ-TASK-007` at `rev: 4`, and a test pinned `@3`
- WHEN the user runs `speck-impact CHG-LATE-20261210`
- THEN the test file is listed as impacted

### REQ-CHANGE-002: Impact ordered by layer
`status: active` · `rev: 1` · `priority: should`

WHEN speck lists impacted files, it SHALL order them designs first, then code in
the configured layer order (data, logic, interface), then tests.

#### REQ-CHANGE-002.1: Layer order
- GIVEN impacted files `src/cli.py` (interface) and `src/model.py` (data)
- WHEN the user runs `speck-impact`
- THEN `src/model.py` is listed before `src/cli.py`

### REQ-CHANGE-003: Write impact into tasks
`status: active` · `rev: 1` · `priority: should`

WHEN the user runs `speck-impact <CHG-ID> --write`, speck SHALL append the impact
list as unchecked tasks to the change's `tasks.md`, unless `--dry-run` is given.

#### REQ-CHANGE-003.1: Appends checklist
- GIVEN a change folder with `tasks.md`
- WHEN the user runs `speck-impact <CHG-ID> --write`
- THEN `tasks.md` ends with an `## Impact` section of `- [ ]` items

### REQ-CHANGE-004: New items with the next free ID
`status: active` · `rev: 3` · `priority: must`

WHEN the user runs `speck-new <kind> ...`, speck SHALL create the item from its
template with the next unused ID, and SHALL NOT overwrite an existing file. A
design's ID is `DES-` and its title as an upper-case NAME; a change's ID is `CHG-`,
that NAME and the date as `YYYYMMDD` (ADR-0019). File and folder names stay
lower-case with `-` between words, and a change folder starts with the date.

#### REQ-CHANGE-004.1: Next requirement number
- GIVEN capability `TASK` with `REQ-TASK-001` and `REQ-TASK-002`
- WHEN the user runs `speck-new req TASK "Recurring tasks"`
- THEN `### REQ-TASK-003: Recurring tasks` is appended to that capability's spec file

#### REQ-CHANGE-004.2: Next decision number
- GIVEN decisions `ADR-0001` and `ADR-0002`
- WHEN the user runs `speck-new adr "Sync strategy"`
- THEN `speck/decisions/adr-0003-sync-strategy.md` is created with `status: open`

#### REQ-CHANGE-004.3: Next goal number
- GIVEN `speck/product/vision.md` with `GOAL-001`
- WHEN the user runs `speck-new goal "Fast feedback"`
- THEN `### GOAL-002: Fast feedback` is appended to `speck/product/vision.md`

#### REQ-CHANGE-004.4: Design ID from its title
- GIVEN no design titled "Domain model"
- WHEN the user runs `speck-new design "Domain model"`
- THEN `speck/architecture/components/domain-model.md` is created with `id: DES-DOMAIN_MODEL`

#### REQ-CHANGE-004.5: Change ID ends in its date
- GIVEN today is 2026-12-10
- WHEN the user runs `speck-new change "Late completion"`
- THEN `speck/changes/2026-12-10-late-completion/proposal.md` is created with `id: CHG-LATE_COMPLETION-20261210`

#### REQ-CHANGE-004.6: Convention joins its area's file
- GIVEN `speck/conventions/coding.md` holding `CONV-CODE-001`
- WHEN the user runs `speck-new conv CODE "Small functions"`
- THEN `### CONV-CODE-002: Small functions` is appended to `speck/conventions/coding.md`, and no other file is created

### REQ-CHANGE-005: Scaffold a repo
`status: active` · `rev: 1` · `priority: must`

WHEN the user runs `speck-init`, speck SHALL create the spec folders, starter
files, `AGENTS.md`, a `CLAUDE.md` that imports it, and `speck.toml`, skipping any file that already exists.

#### REQ-CHANGE-005.1: Existing files are kept
- GIVEN a repo that already has `AGENTS.md`
- WHEN the user runs `speck-init`
- THEN `AGENTS.md` is unchanged and reported as skipped

### REQ-CHANGE-006: Personal templates
`status: active` · `rev: 1` · `priority: should`

WHERE a personal template folder exists (`$SPECK_TEMPLATES`, otherwise
`$XDG_CONFIG_HOME/speck/templates`, otherwise `~/.config/speck/templates`),
speck SHALL use a file in it instead of the built-in template with the same
relative path, for both `speck-init` and `speck-new`.

#### REQ-CHANGE-006.1: Own coding conventions
- GIVEN a personal template folder holding `init/coding.md` with `CONV-CODE-001: Pure logic`
- WHEN the user runs `speck-init` in a new repo
- THEN `speck/conventions/coding.md` holds `CONV-CODE-001: Pure logic`

#### REQ-CHANGE-006.2: No personal folder
- GIVEN no personal template folder
- WHEN the user runs `speck-init`
- THEN the built-in starter files are written

### REQ-CHANGE-007: Close a change
`status: active` | `rev: 1` | `priority: should`

WHEN the user runs `speck-done <CHG-ID>`, speck SHALL close the change by setting
`status: done` in the front matter of its `proposal.md`, and SHALL change nothing
else in that file, but only if the change's impact list is empty and
`speck-check --strict` passes. Otherwise it SHALL exit 1 and change no file. With
`--dry-run` it SHALL report the edit and write nothing.

#### REQ-CHANGE-007.1: Stale items block closing
- GIVEN a change whose impact list names `tests/test_task.py`
- WHEN the user runs `speck-done CHG-LATE-20261210`
- THEN `tests/test_task.py` is printed, the exit code is 1 and `proposal.md` is unchanged

#### REQ-CHANGE-007.2: Failed strict check blocks closing
- GIVEN a change with an empty impact list and a repo where `speck-check --strict` reports an error
- WHEN the user runs `speck-done CHG-LATE-20261210`
- THEN the check findings are printed, the exit code is 1 and `proposal.md` is unchanged

#### REQ-CHANGE-007.3: Only the status line changes
- GIVEN a change with an empty impact list, a passing check and `status: in-progress` in `proposal.md`
- WHEN the user runs `speck-done CHG-LATE-20261210`
- THEN `proposal.md` has `status: done` and every other line, including the trailing comment on the status line, is byte-for-byte the same

#### REQ-CHANGE-007.4: Already done
- GIVEN a change whose `proposal.md` already has `status: done`
- WHEN the user runs `speck-done CHG-LATE-20261210`
- THEN an error says the change is already done, the exit code is 1 and no file is changed

#### REQ-CHANGE-007.5: Unknown change
- GIVEN no change with ID `CHG-NOPE-20990101`
- WHEN the user runs `speck-done CHG-NOPE-20990101`
- THEN an error names the unknown ID and the exit code is 1

#### REQ-CHANGE-007.6: Missing proposal
- GIVEN a change folder that has no `proposal.md`
- WHEN the user runs `speck-done` with that change's ID
- THEN an error says the proposal is missing and the exit code is 1

#### REQ-CHANGE-007.7: Dry run
- GIVEN a change that is ready to close
- WHEN the user runs `speck-done <CHG-ID> --dry-run`
- THEN the report says the status would be set to done and `proposal.md` is unchanged

### REQ-CHANGE-008: Docs in the impact list
`status: active` · `rev: 1` · `priority: should`

WHEN the user runs `speck-impact <CHG-ID>`, speck SHALL also list each `documents`
link from a doc file to an ID that the change modifies or removes, when its pin is
older than the target's current revision, it has no pin, or the target is removed.
Doc files SHALL come after tests in the list.

#### REQ-CHANGE-008.1: Doc page of a modified requirement
- GIVEN a change with `modifies: [REQ-TASK-007]`, `REQ-TASK-007` at `rev: 4`, a test pinned `@3` and `docs/tasks.md` pinned `@3`
- WHEN the user runs `speck-impact CHG-LATE-20261210`
- THEN `docs/tasks.md` is listed after the test file

### REQ-CHANGE-009: Sort IDs with speck-fmt
`status: active` · `rev: 1` · `priority: should`

WHEN the user runs `speck-fmt`, speck SHALL list each code, test, doc or spec file
whose tags or link lists (front matter, status lines, field bullets) would get an `unsorted-ids` or `long-tag`
warning (REQ-CHECK-013, REQ-CHECK-016), and SHALL exit 1 if there is one. With
`--write` it SHALL rewrite them and exit 0: IDs in ID order without repeats; a tag
on several lines, or on one line past `tag_line_length`, as one line per kind, and
lines of one kind split to stay within `tag_line_length`. It SHALL change no other
character of the file.

#### REQ-CHANGE-009.1: Dry run lists and writes nothing
- GIVEN `src/app/store.py` with the line `implements: REQ-A-002@1, REQ-A-001@1`
- WHEN the user runs `speck-fmt`
- THEN `src/app/store.py` is listed, the file is unchanged and the exit code is 1

#### REQ-CHANGE-009.2: Write sorts a tag
- GIVEN `src/app/store.py` with the line `    implements: REQ-A-002@1, DES-STORE, REQ-A-001@1`
- WHEN the user runs `speck-fmt --write`
- THEN the line is `    implements: REQ-A-001@1, REQ-A-002@1, DES-STORE`

#### REQ-CHANGE-009.3: A tag on several lines gets one kind per line
- GIVEN `src/app/store.py` with the lines `implements: REQ-A-001@1, DES-STORE` and `implements: ADR-0001, REQ-A-002@1`
- WHEN the user runs `speck-fmt --write`
- THEN the lines are `implements: REQ-A-001@1, REQ-A-002@1`, `implements: DES-STORE` and `implements: ADR-0001`

#### REQ-CHANGE-009.4: A long tag is split by kind and length
- GIVEN `speck.toml` with `tag_line_length = 40` and the line `implements: REQ-A-001@1, REQ-A-002@1, REQ-A-003@1, DES-STORE`
- WHEN the user runs `speck-fmt --write`
- THEN each line is at most 40 characters or holds one ID, holds one kind, and the IDs read in ID order

#### REQ-CHANGE-009.5: Front matter list sorted in place
- GIVEN a design with front matter `satisfies: [REQ-A-002@1, REQ-A-001@1]  # note`
- WHEN the user runs `speck-fmt --write`
- THEN the line is `satisfies: [REQ-A-001@1, REQ-A-002@1]  # note`

#### REQ-CHANGE-009.7: Status line sorted in place
- GIVEN a convention whose status line is `` `status: active` · `from: ADR-0012, ADR-0002` · `check: review` ``
- WHEN the user runs `speck-fmt --write`
- THEN the line is `` `status: active` · `from: ADR-0002, ADR-0012` · `check: review` ``

#### REQ-CHANGE-009.6: A tag line with prose is left alone
- GIVEN `tests/test_store.py` with the line `# verifies: REQ-A-002.1@1, REQ-A-001.1@1 (edge case)`
- WHEN the user runs `speck-fmt --write`
- THEN the file is unchanged
