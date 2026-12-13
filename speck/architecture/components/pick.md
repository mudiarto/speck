---
id: DES-PICK
status: active
satisfies: [REQ-PICK-001@2, REQ-PICK-002@1, REQ-PICK-003@1, REQ-PICK-004@1, REQ-PICK-005@1, REQ-PICK-006@1, REQ-PICK-007@2, REQ-PICK-008@2]
decisions: [ADR-0014, ADR-0015]
code: [src/speck/pick.py, src/speck/commands/browse.py]
---
# Picker

## Responsibility

Browse the graph (DES-GRAPH) with fzf and open items in the editor. All list, preview and
editor-command building is pure code in `pick.py`; `commands/browse.py` starts fzf and
the editor. The picker never reads spec files (REQ-PICK-008).

## Data model

| Entity | Fields | Invariants | Needed by |
| --- | --- | --- | --- |
| `GraphDoc` | the `speck-graph --json` dict, loaded once per run | read-only | REQ-PICK-008 |
| `View` | `kind` (`groups`, `group`, `neighbors`), `subject` (group or node ID) | | REQ-PICK-001, 002 |
| `State` | `stack` (list of `View`), `came_from` (node ID or none) | kept in a temp file per run | REQ-PICK-003, 005 |
| `Key` | `fzf_key`, `action`, `label` | the table `KEYS` is the only place keys are named | REQ-PICK-006 |

## Interface

- `lines_for(doc, view) -> list[str]`: tab-separated `id<TAB>display` lines. Groups show
  `1-GOAL (5)`; nodes show `ID  title  [badges]`. Neighbors are every edge end in either
  direction, sorted by group then id (REQ-PICK-002).
- `preview_for(doc, node_id, width) -> str`: node on top, neighbors grouped, `ID  title`
  cut to `width` (REQ-PICK-004).
- `editor_command(editor, node, came_from) -> list[str]`: `[editor, "+<line>", file]`;
  for `vim` or `nvim` and a code or test node with a `came_from`, add
  `-c "let @/='<ID>'"` so `n` finds the next tag (REQ-PICK-005). The pattern is escaped
  so an ID cannot inject an editor command.
- `KEYS: tuple[Key, ...]` and `header(keys) -> str`; fzf `--bind` arguments are built from the
  same tuple (REQ-PICK-006).
- `speck-browse`: runs `speck-graph --json` once, saves it with the `State` in a temp
  directory, then starts `fzf` whose bindings call back into `speck-browse` with hidden
  options (`step`, `emit`, `preview`, `edit`). It needs a recent fzf (`transform`,
  `reload`, `execute`); tested with 0.74.5. The temp directory is removed on exit.

## Behaviour

- Start: groups view (REQ-PICK-001.1). Right on a group opens that group; right on a node opens its
  neighbors and sets `came_from` to that node (REQ-PICK-002). A node with no neighbors keeps
  the list and shows a message (REQ-PICK-002.3).
- Left pops the stack; at the bottom it does nothing (REQ-PICK-003.3). `ctrl-g` clears the stack.
- Enter on a node runs `editor_command` with fzf's `execute`, so fzf waits and comes back
  to the same list and cursor when the editor quits (DES-PICK-004). Enter on a group opens it.
- Before starting, check `fzf` on the PATH and `$EDITOR` set; otherwise error, exit 1
  (REQ-PICK-007). No fallback editor: a wrong guess would open something the user did not choose.

## Derived requirements

### DES-PICK-001: Keys are named in one table only
`status: active` | `rev: 1` | `from: ADR-0015`

`KEYS` is the only place a key name appears. The fzf bindings and the header are
both built from it, so a changed key moves both (REQ-PICK-006.2).

### DES-PICK-002: The graph is built once per run
`status: active` | `rev: 1` | `from: QUAL-004`

`speck-graph` runs once when the picker starts; later moves read the saved copy.
A spec edited in the editor shows up the next time the picker starts, not during a run.

### DES-PICK-003: An ID in a search pattern is escaped
`status: active` | `rev: 1` | `from: QUAL-003`

IDs and paths are passed to the editor as separate arguments, never through a
shell string, and the search pattern escapes quotes and backslashes, so a hostile
title or filename cannot run a command.

### DES-PICK-004: Quitting the editor returns to the same list
`status: active` | `rev: 1` | `from: REQ-PICK-005`

The editor runs as a child of fzf and fzf stays alive, so after the editor quits
the user is on the same list, at the same item, with the same query. A spec edited
in the editor shows up the next time the picker starts (DES-PICK-002).

## Trade-offs and limits

- Plain arrows lose search-box cursor movement (ADR-0015).
- The back stack and `came_from` live for one run; nothing is remembered between runs.
- A file with many tags opens at the first; `n` finds the rest (only for IDs the user came from).
