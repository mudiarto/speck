---
id: ADR-0015
status: accepted        # open | proposed | accepted | rejected | superseded
date: 2026-11-24
area: ui          # tech | ui | data | product
affects: [REQ-PICK-003, REQ-PICK-006]
---
# Picker keys are one table: right and left arrows

## Context and problem

`speck-browse` needs keys to open a node's neighbors, go back, jump to the groups
list and open the editor. fzf uses the arrow keys for the search box cursor, so
binding them costs something. Which keys, and how do we make them easy to change?

## Decision drivers

- The developer wants to move into a node and back out like a file manager.
- The keys must always be visible, so none has to be remembered (REQ-PICK-006).
- The choice is a first try and likely to change.

## Options

- A. Plain `right` (open neighbors), `left` (back), `ctrl-g` (groups), `enter` (edit).
- B. `shift-right` and `shift-left` instead; plain arrows keep moving the search cursor.
- C. Vim-style `ctrl-l`, `ctrl-h`, `ctrl-o`.

## Decision

Chosen: A, as a first try. The bindings live in one table in one module and the
on-screen header is built from the same table (REQ-PICK-006.2), so changing a key
is a one-line edit. We lose cursor movement inside the search box; backspace
still works. If that hurts, supersede this ADR with B.

## Consequences

- Good: the keys feel like a file manager, and the header shows them.
- Bad: left and right no longer move the cursor in the query text.

## Confirmation

REQ-PICK-006.2 changes a key in the table and checks the binding and the header move together.
