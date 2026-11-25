---
id: TP-0002
title: Spec viewer edge cases
status: active
origin: Cases the scenarios of REQ-GRAPH and REQ-PICK do not spell out (DES-graph, DES-pick)
---
# Spec viewer edge cases

## TP-0002.1: State is always the first flag
- covers: REQ-GRAPH-005.1@1
- level: unit
- GIVEN requirements in every state of `speck-status`, built from one repo
- WHEN `requirement_states` and `requirement_flags` run
- THEN the state of each requirement equals its first flag, or `verified` when it has none

## TP-0002.2: Two links between the same pair give two edges
- covers: REQ-GRAPH-003.1@1
- level: unit
- GIVEN `DES-store` that both `satisfies` and `decisions`-links `REQ-TASK-001`
- WHEN the graph is built
- THEN `edges` holds two edges, one per relation, and the neighbors list shows `REQ-TASK-001` once

## TP-0002.3: A file tagged for two IDs is one node
- covers: REQ-GRAPH-001.1@1
- level: unit
- GIVEN `src/store.py` tagged `implements: REQ-TASK-001@1` on line 3 and `REQ-TASK-002@1` on line 9
- WHEN the graph is built
- THEN there is one node `src/store.py` with `line` 3 and two `implements` edges

## TP-0002.4: Test files are not code
- covers: REQ-GRAPH-004.1@1
- level: unit
- GIVEN `tests/test_store.py` tagged `verifies: REQ-TASK-001.1@1`
- WHEN the graph is built
- THEN its node has `kind` `test`

## TP-0002.5: Scenario targets keep their own node
- covers: REQ-GRAPH-003.1@1
- level: unit
- GIVEN a test case that `covers` `REQ-TASK-001.1@1`
- WHEN the graph is built
- THEN the edge ends at `REQ-TASK-001.1`, not at `REQ-TASK-001`

## TP-0002.6: Groups sort as text
- covers: REQ-GRAPH-004.1@1
- level: unit
- GIVEN the nine groups of DES-graph
- WHEN they are sorted as plain strings
- THEN the order is `1-GOAL` to `9-CHG`

## TP-0002.7: A title with a tab does not break a line
- covers: REQ-PICK-001.2@2
- level: unit
- GIVEN a node titled `Add<TAB>a task`
- WHEN the list lines are built
- THEN the line has exactly one tab between the ID and the display text

## TP-0002.8: A hostile ID cannot reach the editor as a command
- covers: REQ-PICK-005.2@1
- level: unit
- GIVEN `came_from` is `X'; !rm -rf ~; '` and the editor is `nvim`
- WHEN `editor_command` is built
- THEN the search pattern has the quote escaped and the command is a list, not a shell string

## TP-0002.9: Editor with arguments
- covers: REQ-PICK-005.3@1
- level: unit
- GIVEN `$EDITOR` is `nvim -u NONE`
- WHEN `editor_command` is built
- THEN the first two arguments are `nvim` and `-u NONE` split as words, then the line and file

## TP-0002.10: Empty graph
- covers: REQ-PICK-001.1@2
- level: unit
- GIVEN a graph with no nodes
- WHEN the groups list is built
- THEN the list is empty and `speck-browse` exits 1 with a message that the spec has no items

## TP-0002.11: Missing tool errors go to stderr
- covers: REQ-PICK-007.1@2
- level: unit
- GIVEN neither `fzf` nor `$EDITOR`
- WHEN `speck-browse` runs
- THEN the first error names `fzf`, nothing is printed to stdout, the exit code is 1
