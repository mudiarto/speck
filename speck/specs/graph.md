---
capability: GRAPH
title: Spec graph
serves: [GOAL-006]
---
# Spec graph

## Purpose

One machine-readable picture of the whole spec as a graph: every item, every code
and test file, and every typed link between them. It is the shared base for the
terminal viewers (`speck-browse` now, a TUI later), so they never parse spec files
themselves.

## Requirements

### REQ-GRAPH-001: Graph document
`status: active` | `rev: 1` | `priority: must`

WHEN the user runs `speck-graph --json`, speck SHALL write one JSON object with a
`nodes` list and an `edges` list, covering every spec item, every code file and
every test file that carries an ID tag.

#### REQ-GRAPH-001.1: Items and files become nodes
- GIVEN a repo with `GOAL-001`, `REQ-TASK-001`, and `src/store.py` tagged `implements: REQ-TASK-001@1`
- WHEN the user runs `speck-graph --json`
- THEN `nodes` holds one node for each of `GOAL-001`, `REQ-TASK-001` and `src/store.py`

#### REQ-GRAPH-001.2: A repo with no spec
- GIVEN a folder with no `speck/` folder
- WHEN the user runs `speck-graph --json`
- THEN an error goes to stderr and the exit code is 1

### REQ-GRAPH-002: Node fields
`status: active` | `rev: 1` | `priority: must`

The system SHALL give every node an `id`, a `kind`, a `title`, a `group`, a `file`
and a `line`, so a viewer can list it, sort it and open it without reading
anything else. An item's `line` is where it is defined; a code or test file's
`line` is its first ID tag.

#### REQ-GRAPH-002.1: Item node
- GIVEN `REQ-TASK-001` titled "Add a task", defined at line 12 of `speck/specs/task.md`
- WHEN the user runs `speck-graph --json`
- THEN its node has `kind` `requirement`, `title` "Add a task", `file` `speck/specs/task.md` and `line` 12

#### REQ-GRAPH-002.2: Code file node
- GIVEN `src/store.py` whose first tag is on line 3
- WHEN the user runs `speck-graph --json`
- THEN its node has `id` `src/store.py`, `kind` `code`, `title` `src/store.py` and `line` 3

### REQ-GRAPH-003: Typed edges
`status: active` | `rev: 1` | `priority: must`

The system SHALL write one edge for every link in the spec, with a `source`, a
`target` and the link's `relation` (such as `serves`, `satisfies`, `covers`,
`affects`, `from`, `implements` or `verifies`), and SHALL leave out an edge whose
target is not a node.

#### REQ-GRAPH-003.1: Design satisfies requirement
- GIVEN `DES-store` with `satisfies: [REQ-TASK-001@1]`
- WHEN the user runs `speck-graph --json`
- THEN `edges` holds one edge from `DES-store` to `REQ-TASK-001` with relation `satisfies`

#### REQ-GRAPH-003.2: Code implements requirement
- GIVEN `src/store.py` tagged `implements: REQ-TASK-001@1`
- WHEN the user runs `speck-graph --json`
- THEN `edges` holds one edge from `src/store.py` to `REQ-TASK-001` with relation `implements`

#### REQ-GRAPH-003.3: Dangling target
- GIVEN a design that `satisfies` `REQ-GONE-001`, which has no definition
- WHEN the user runs `speck-graph --json`
- THEN no edge points at `REQ-GONE-001`, and the exit code is 0

### REQ-GRAPH-004: Numbered groups
`status: active` | `rev: 1` | `priority: must`

The system SHALL give every node a `group` that starts with a number, so that
sorting groups alphabetically puts the layers in reading order (goals, then
requirements, then designs, decisions, test plans and code), and SHALL give kinds
outside those layers numbers after the code group.

#### REQ-GRAPH-004.1: Layer order
- GIVEN a goal, a requirement and a design
- WHEN the user runs `speck-graph --json`
- THEN their groups are `1-GOAL`, `2-REQ` and `3-DES`, which sort in that order

#### REQ-GRAPH-004.2: Outside the layers
- GIVEN a quality `QUAL-001` and a code file
- WHEN the user runs `speck-graph --json`
- THEN the group of `QUAL-001` sorts after the group of the code file

### REQ-GRAPH-005: State and flags
`status: active` | `rev: 1` | `priority: must`

The system SHALL give every active requirement a `state` equal to the state
`speck-status` reports for it, and a `flags` list with every condition that
applies to it (`stale`, `not-designed`, `not-built`, `not-verified`, `blocked`),
and SHALL give every other node a `state` of null and an empty `flags` list.

#### REQ-GRAPH-005.1: Several problems at once
- GIVEN an active requirement that is stale and has no code
- WHEN the user runs `speck-graph --json`
- THEN its `state` is `stale` and its `flags` hold `stale` and `not-built`

#### REQ-GRAPH-005.2: Healthy requirement
- GIVEN a verified requirement
- WHEN the user runs `speck-graph --json`
- THEN its `state` is `verified` and its `flags` list is empty

#### REQ-GRAPH-005.3: Not a requirement
- GIVEN a goal `GOAL-001`
- WHEN the user runs `speck-graph --json`
- THEN its `state` is null and its `flags` list is empty

### REQ-GRAPH-006: Open questions
`status: active` | `rev: 1` | `priority: must`

The system SHALL set `open_question` to true on a node whose section holds a
`[NEEDS CLARIFICATION: ...]` marker, and on every decision whose status is `open`
or `proposed`, and to false on every other node.

#### REQ-GRAPH-006.1: Marker in a requirement
- GIVEN `REQ-TASK-001` whose section holds `[NEEDS CLARIFICATION: max length?]`
- WHEN the user runs `speck-graph --json`
- THEN the node for `REQ-TASK-001` has `open_question` true

#### REQ-GRAPH-006.2: Open decision
- GIVEN `ADR-0004` with `status: open`
- WHEN the user runs `speck-graph --json`
- THEN the node for `ADR-0004` has `open_question` true

### REQ-GRAPH-007: Stable order
`status: active` | `rev: 1` | `priority: should`

The system SHALL list nodes sorted by `group`, then `id`, and edges sorted by
`source`, `target` and `relation`, so that the same spec always gives the same
document.

#### REQ-GRAPH-007.1: Same spec, same output
- GIVEN an unchanged repo
- WHEN the user runs `speck-graph --json` twice
- THEN the two outputs are identical
