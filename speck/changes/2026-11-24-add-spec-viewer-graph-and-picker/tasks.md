# Tasks: Add spec viewer: graph and picker

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `Node`, `Edge`, `Graph` dataclasses and the group table (REQ-GRAPH-002@1, REQ-GRAPH-004@1, DES-GRAPH "Data model", "Groups")
- [x] `GraphDoc`, `View`, `State`, `Key` and the `KEYS` table (REQ-PICK-006@1, DES-PICK "Data model", DES-PICK-001)

## Logic
- [x] `progress.requirement_flags`; `requirement_states` returns its first flag (REQ-GRAPH-005@1, DES-PROGRESS "Behaviour")
- [x] `graph.build_graph` and `graph_to_dict`: nodes, typed edges, dangling edges dropped, open questions, stable order (REQ-GRAPH-001@1, REQ-GRAPH-003@1, REQ-GRAPH-006@1, REQ-GRAPH-007@1, DES-GRAPH "Behaviour")
- [x] `pick.lines_for` and `pick.preview_for` (REQ-PICK-001@1, REQ-PICK-002@1, REQ-PICK-004@1, DES-PICK "Interface")
- [x] `pick.editor_command` with the vim and nvim search and escaping (REQ-PICK-005@1, DES-PICK-003)
- [x] Back stack and `came_from` transitions as pure functions (REQ-PICK-003@1, DES-PICK "Behaviour")

## Interface
- [x] `commands/graph.py` and the `speck-graph` script in pyproject.toml (REQ-GRAPH-001@1, DES-CLI "Viewer commands")
- [x] `commands/pick.py` and the `speck-pick` script: tool checks, graph once, fzf bindings and header from `KEYS`, `execute` the editor (REQ-PICK-006@1, REQ-PICK-007@1, REQ-PICK-008@1, DES-PICK-002)
- [x] `graph` and `pick` recipes in `bin/speck`

## Tests
- [x] `tests/test_graph.py`: one test per scenario REQ-GRAPH-001.1 to REQ-GRAPH-007.1 and TP-0002
- [x] `tests/test_pick.py`: one test per scenario REQ-PICK-001.1 to REQ-PICK-008.1 and TP-0002
- [x] Existing `requirement_states` tests still pass unchanged
