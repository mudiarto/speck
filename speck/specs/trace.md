---
capability: TRACE
title: Trace and context
serves: [GOAL-003]
---
# Trace and context

## Purpose

Answer "what is connected to this ID?" for people, and "what do I need to read?"
for agents.

## Requirements

### REQ-TRACE-001: Trace one ID
`status: active` · `rev: 1` · `priority: must`

WHEN the user runs `speck-trace <ID>`, speck SHALL print the item's definition
location, its children, the links it makes, and every link that points at it.

#### REQ-TRACE-001.1: Requirement with design and test
- GIVEN `REQ-TASK-007` satisfied by `DES-store` and verified by `tests/test_store.py`
- WHEN the user runs `speck-trace REQ-TASK-007`
- THEN the output lists `DES-store` and `tests/test_store.py` as incoming links

#### REQ-TRACE-001.2: Unknown ID
- GIVEN no item `REQ-NOPE-001`
- WHEN the user runs `speck-trace REQ-NOPE-001`
- THEN an error goes to stderr and the exit code is 1

### REQ-TRACE-002: Agent context
`status: active` · `rev: 2` · `priority: must`

WHEN the user runs `speck-context <ID>...`, speck SHALL print, as Markdown, the
source section that defines each ID and the full text of each linked design,
decision, convention, quality and goal, each once. A goal counts as linked when
the item, or the capability file that holds it, `serves` it.

#### REQ-TRACE-002.1: Requirement section only
- GIVEN `REQ-TASK-007` in a spec file with other requirements
- WHEN the user runs `speck-context REQ-TASK-007`
- THEN the output holds `REQ-TASK-007` and its scenarios, and not the other requirements

#### REQ-TRACE-002.2: Goal through the capability
- GIVEN `REQ-TASK-007` in a spec file whose front matter says `serves: [GOAL-001]`
- WHEN the user runs `speck-context REQ-TASK-007`
- THEN the output includes the section of `GOAL-001`

### REQ-TRACE-003: Coverage matrix
`status: active` · `rev: 1` · `priority: should`

WHEN the user runs `speck-matrix`, speck SHALL print one row per requirement with
its status, revision, and the designs, tests and code linked to it.

#### REQ-TRACE-003.1: Matrix row
- GIVEN `REQ-TASK-007` with one design and two tests
- WHEN the user runs `speck-matrix`
- THEN the row for `REQ-TASK-007` lists one design and two tests
