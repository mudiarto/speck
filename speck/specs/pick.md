---
capability: PICK
title: Terminal picker
serves: [GOAL-006]
---
# Terminal picker

## Purpose

Browse the spec as a graph from the terminal with `fzf`, move between layers
(goal, requirement, design, decision, test plan, code), and open any item in the
editor. The picker only shows what `speck-graph` gives it.

## Requirements

### REQ-PICK-001: Start at the groups
`status: active` | `rev: 2` | `priority: must`

WHEN the user runs `speck-browse`, speck SHALL show the list of groups in the graph,
in group order, each with its number of nodes, and WHEN the user opens a group,
speck SHALL list the nodes of that group.

#### REQ-PICK-001.1: Groups first
- GIVEN a spec with 5 goals and 20 requirements
- WHEN the user runs `speck-browse`
- THEN the first two lines are `1-GOAL (5)` and `2-REQ (20)`

#### REQ-PICK-001.2: Open a group
- GIVEN the groups list with the cursor on `1-GOAL (5)`
- WHEN the user presses the right arrow
- THEN the list shows the 5 goals, each as its ID and title

### REQ-PICK-002: Follow links both ways
`status: active` | `rev: 1` | `priority: must`

WHEN the user presses the right arrow on a node, speck SHALL list every node
linked to it, whichever way the link points, sorted by group and then by ID, each
line showing the ID, the title and the node's state and open-question badges.

#### REQ-PICK-002.1: Neighbors of a goal
- GIVEN `GOAL-006` served by `REQ-GRAPH-001` and `REQ-PICK-001`
- WHEN the user presses the right arrow on `GOAL-006`
- THEN the list shows `REQ-GRAPH-001` and `REQ-PICK-001`, each with its title

#### REQ-PICK-002.2: Both directions
- GIVEN `REQ-GRAPH-001` served by `GOAL-006` and satisfied by `DES-graph`
- WHEN the user presses the right arrow on `REQ-GRAPH-001`
- THEN the list shows `GOAL-006` before `DES-graph`

#### REQ-PICK-002.3: No neighbors
- GIVEN a node with no links
- WHEN the user presses the right arrow on it
- THEN the list stays as it is and a message says the node has no links

### REQ-PICK-003: Go back and jump home
`status: active` | `rev: 1` | `priority: must`

WHEN the user presses the left arrow, speck SHALL return to the list shown before
the last move, and WHEN the user presses `ctrl-g`, speck SHALL return to the groups
list, from any depth.

#### REQ-PICK-003.1: Back one step
- GIVEN the user went from the groups list into `1-GOAL` and then into the neighbors of `GOAL-006`
- WHEN the user presses the left arrow
- THEN the list shows the goals again

#### REQ-PICK-003.2: Jump home
- GIVEN the user is three moves deep
- WHEN the user presses `ctrl-g`
- THEN the groups list is shown

#### REQ-PICK-003.3: Nothing to go back to
- GIVEN the groups list is shown
- WHEN the user presses the left arrow
- THEN the groups list stays as it is

### REQ-PICK-004: Preview of neighbors
`status: active` | `rev: 1` | `priority: should`

WHILE a node is highlighted, speck SHALL show beside the list a small tree of that
node and its neighbors, grouped by group, each line with the ID, the title cut to
fit, and the state badge, so the user can see what pressing the right arrow would open.

#### REQ-PICK-004.1: Tree with titles
- GIVEN `REQ-GRAPH-001` highlighted, with neighbors `GOAL-006` and `DES-graph`
- WHEN the preview is drawn
- THEN it shows `REQ-GRAPH-001` on top, then `1-GOAL` with `GOAL-006` and its title, then `3-DES` with `DES-graph` and its title

### REQ-PICK-005: Open in the editor
`status: active` | `rev: 1` | `priority: must`

WHEN the user presses enter on a node, speck SHALL open the node's file in
`$EDITOR` at the node's line. WHERE the editor is `vim` or `nvim` and the node is a
code or test file, speck SHALL also start a search for the ID of the node the user
came from, so that `n` jumps to the next tag for that ID.

#### REQ-PICK-005.1: Requirement
- GIVEN `$EDITOR` is `nvim` and `REQ-TASK-001` is defined at line 12 of `speck/specs/task.md`
- WHEN the user presses enter on `REQ-TASK-001`
- THEN nvim opens `speck/specs/task.md` at line 12

#### REQ-PICK-005.2: Code file, found from a requirement
- GIVEN `$EDITOR` is `nvim` and the user reached `src/store.py` from `REQ-TASK-001`
- WHEN the user presses enter on `src/store.py`
- THEN nvim opens `src/store.py` at its first tag line with a search for `REQ-TASK-001` active

#### REQ-PICK-005.3: Another editor
- GIVEN `$EDITOR` is `nano` and the user reached `src/store.py` from `REQ-TASK-001`
- WHEN the user presses enter on `src/store.py`
- THEN nano opens `src/store.py` at its first tag line, with no search

### REQ-PICK-006: Keys on screen
`status: active` | `rev: 1` | `priority: must`

The system SHALL show every key the picker binds, with what it does, in a header
that stays on screen, and SHALL take the header and the key bindings from the same
table, so they cannot disagree.

#### REQ-PICK-006.1: Header lists the keys
- GIVEN the picker is running
- WHEN the screen is drawn
- THEN the header names the right arrow, the left arrow, `ctrl-g`, enter and escape, each with its action

#### REQ-PICK-006.2: One table
- GIVEN the key table is changed so that going back is `ctrl-o`
- WHEN the picker starts
- THEN `ctrl-o` goes back and the header says so, with no other change

### REQ-PICK-007: Missing tools
`status: active` | `rev: 2` | `priority: must`

IF `fzf` is not on the PATH or `$EDITOR` is not set, THEN `speck-browse` SHALL print
an error that names the missing tool or variable to stderr and exit with code 1,
and SHALL NOT guess a replacement.

#### REQ-PICK-007.1: No fzf
- GIVEN `fzf` is not on the PATH
- WHEN the user runs `speck-browse`
- THEN stderr says `fzf` was not found and the exit code is 1

#### REQ-PICK-007.2: No editor
- GIVEN `$EDITOR` is not set
- WHEN the user runs `speck-browse`
- THEN stderr says `EDITOR` is not set and the exit code is 1

### REQ-PICK-008: Only the graph
`status: active` | `rev: 2` | `priority: must`

The system SHALL build every list and preview of `speck-browse` from the document
`speck-graph --json` gives, and SHALL NOT read spec files itself, so the viewer
holds no spec logic.

#### REQ-PICK-008.1: Same data as the graph
- GIVEN a `speck-graph` that reports one extra node `GOAL-099`
- WHEN the user opens the `1-GOAL` group
- THEN `GOAL-099` is listed, with no change to the picker
