---
id: CHG-2026-11-24-add-spec-viewer-graph-and-picker
status: approved         # draft | approved | in-progress | done | dropped
adds: [REQ-GRAPH-001, REQ-GRAPH-002, REQ-GRAPH-003, REQ-GRAPH-004, REQ-GRAPH-005, REQ-GRAPH-006, REQ-GRAPH-007, REQ-PICK-001, REQ-PICK-002, REQ-PICK-003, REQ-PICK-004, REQ-PICK-005, REQ-PICK-006, REQ-PICK-007, REQ-PICK-008]
modifies: []
removes: []
decisions: [ADR-0014, ADR-0015]
---
# Add spec viewer: graph and picker

## Why

GOAL-006: the developer wants to move between vision, requirements, designs,
decisions, tests and code, and open any of them in the editor, without holding the
context in their head. `speck-trace` answers one ID at a time; nothing shows the
whole graph or lets you walk it.

## What changes

- New `speck-graph --json` (REQ-GRAPH-*): every item, code file and test file as a node,
  every link as a typed edge, with numbered groups, state, flags and open-question
  badges. It is the shared base for every viewer.
- New `speck-pick` (REQ-PICK-*): an fzf picker over that graph. Right arrow follows links,
  left arrow goes back, `ctrl-g` returns to the groups, enter opens the editor at
  file:line (with a search for the ID you came from in vim and nvim).
- `progress.requirement_flags` next to `requirement_states`, so `state` and `flags`
  come from one source (DES-progress). No change in behaviour for `speck-status` or the loop.

## Out of scope

- The Textual TUI (v1 view only; later change, with its own ADR for Textual).
- Inbox actions from the viewer (v2) and an LSP.
- Per-tag code nodes (one node per file, ADR-0014 discussion; edges stay compatible).

## Risks and open questions

- ADR-0014 (fzf) and ADR-0015 (keys) are `proposed`: they block REQ-PICK-001,
  -003, -006 and -007 until accepted.
- Left and right arrows no longer move the cursor in fzf's search box (ADR-0015).
- `become(...)` in fzf needs fzf 0.38 or newer; fzf here is 0.74.5.
- Defaults chosen without asking, to review: `speck-graph` and `speck-pick` as command
  names; `$EDITOR` unset is an error, not a fallback (REQ-PICK-007); a node's "came from"
  is the node the user last opened neighbors of.
