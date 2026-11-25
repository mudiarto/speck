---
id: ADR-0014
status: accepted        # open | proposed | accepted | rejected | superseded
date: 2026-11-24
area: tech          # tech | ui | data | product
affects: [REQ-PICK-001, REQ-PICK-007]
---
# fzf is the terminal picker

## Context and problem

GOAL-006 needs a way to browse the spec graph and open an item in the editor from
the terminal, soon, and without a new Python dependency (principle 6 asks for a
reason for each). Which tool draws the first picker?

## Decision drivers

- The first viewer should be small, so the graph document can be proven before a bigger UI.
- The developer already uses `fzf` and `nvim` (see the interview in the goal).
- Principle 6: no new runtime dependency without a reason.
- The picker must hold no spec logic (REQ-PICK-008).

## Options

- A. `fzf` as an external program: speck prints lines, fzf draws, reloads and previews.
- B. A built-in picker (for example `prompt_toolkit` or a curses loop in Python).
- C. Go straight to the Textual TUI and skip the picker.

## Decision

Chosen: A. fzf gives fuzzy search, a preview pane and key bindings with a few
flags, and it adds no Python dependency. `speck-browse` checks that `fzf` is on the
PATH and says so if not (REQ-PICK-007). Not chosen: B, because it means writing
and testing a picker that fzf already is; C, because the TUI needs the graph
first, and Textual is a decision of its own (an ADR when the TUI is specified).

## Consequences

- Good: no new Python dependency; a small amount of code; fuzzy search for free.
- Bad: fzf must be installed separately; its state lives in the shell command
  strings it runs, so navigation history is kept in a temporary file by `speck-browse`.
- Bad: fzf's look cannot be changed much; a richer UI waits for the TUI.

## Confirmation

REQ-PICK-007.1 checks the error when `fzf` is missing; review that
`pyproject.toml` gains no dependency in this change.
