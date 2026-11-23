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
- WHEN the user runs `speck-impact CHG-2026-12-10-late`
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
`status: active` · `rev: 1` · `priority: must`

WHEN the user runs `speck-new <kind> ...`, speck SHALL create the item from its
template with the next unused ID, and SHALL NOT overwrite an existing file.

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
