---
id: DES-GRAPH
status: active
satisfies: [REQ-GRAPH-001@1, REQ-GRAPH-002@1, REQ-GRAPH-003@1, REQ-GRAPH-004@1, REQ-GRAPH-005@1, REQ-GRAPH-006@1, REQ-GRAPH-007@1]
decisions: []
code: [src/speck/graph.py, src/speck/commands/graph.py]
---
# Graph

## Responsibility

Turn a `Repo` into one read-only document of nodes and edges for viewers. Pure
logic over the model and DES-PROGRESS; the command only prints it (CONV-CODE-004).

## Data model

| Entity | Fields | Invariants | Needed by |
| --- | --- | --- | --- |
| `Node` | `id`, `kind`, `title`, `group`, `file`, `line`, `state` (or null), `flags` (tuple), `open_question` (bool) | `id` unique; `group` starts with a digit; `flags` empty unless `state` is not null | REQ-GRAPH-002, 004, 005, 006 |
| `Edge` | `source`, `target`, `relation` | both ends are node IDs | REQ-GRAPH-003 |
| `Graph` | `nodes` (sorted by group, id), `edges` (sorted by source, target, relation) | every edge end is in `nodes` | REQ-GRAPH-001, 007 |

Node kinds are the item kinds of the domain model, plus `code` and `test` for files.
A file is `test` when it is among `repo.test_files`, otherwise `code`.

## Groups

| Group | Kinds |
| --- | --- |
| `1-GOAL` | goal |
| `2-REQ` | requirement, scenario |
| `3-DES` | design, derived |
| `4-ADR` | decision |
| `5-TP` | test-plan, test-case |
| `6-CODE` | code, test |
| `7-CONV` | convention |
| `8-QUAL` | quality |
| `9-CHG` | change |

WHY numbered, with gaps for outside kinds last: the viewer sorts groups as plain
text, so the layer order lives in the data and a viewer needs no table (REQ-GRAPH-004).

## Interface

- `build_graph(repo, states, flags) -> Graph`: pure. `states` and
  `flags` come from DES-PROGRESS; markers come from `repo.markers` (`Marker.item_id`). An ID tag in a file makes the file a node; its `line` is the
  first tag's line.
- `graph_to_dict(graph) -> dict`: the JSON form, `{"nodes": [...], "edges": [...]}`.
- `speck-graph [--json] [--root PATH]` (commands/graph.py): prints the dict with
  `--json`; without it prints one line, "N nodes, M edges". Exit 1 if there is no
  `speck/` folder (REQ-GRAPH-001.2). No writes, so QUAL-003 does not apply.

## Behaviour

- Nodes: every `repo.items` entry, plus one per code or test file that holds a tag
  (REQ-GRAPH-001.1). A code node's `title` is its path (REQ-GRAPH-002.2).
- Edges: every `repo.links` entry whose `source_id` (or, for code and tests, the file)
  and `target_id` (without `@rev`) are nodes; others are dropped (REQ-GRAPH-003.3).
  A scenario target maps to its own node, not its requirement.
- `state` and `flags` from DES-PROGRESS for active requirements; null and empty otherwise (REQ-GRAPH-005).
- `open_question` is true for a node that holds a marker, or a decision whose status
  is `open` or `proposed` (REQ-GRAPH-006).

## Derived requirements

### DES-GRAPH-001: Edge order does not depend on parse order
`status: active` | `rev: 1` | `from: REQ-GRAPH-007`

Nodes and edges are sorted before they are written, so moving a requirement within
a file, or renaming a file, changes only the lines that moved. This keeps diffs of
saved graphs small.

### DES-GRAPH-002: A dropped edge is not an error
`status: active` | `rev: 1` | `from: REQ-GRAPH-003.3`

An edge to a missing node is left out and `speck-check` is the place that reports
it. The graph never fails because the spec has a broken link, so the viewer can
still be used to find it.

### DES-GRAPH-003: A capability's `serves` reaches each of its requirements
`status: active` | `rev: 1` | `from: REQ-GRAPH-003`

A `serves` written in a capability file's front matter belongs to no single item.
The graph gives every requirement defined in that file its own `serves` edge to the
goal, so a goal's neighbors list the requirements that serve it, as they do for
`speck-context` (REQ-TRACE-002.2).

## Trade-offs and limits

- One node per file, not per tag (discussed in the interview). A file with many tags
  has one `line`, the first; the picker searches for the rest (REQ-PICK-005).
- The `--json` form is one object on one line (QUAL-001), not JSON Lines: viewers
  load it whole.
