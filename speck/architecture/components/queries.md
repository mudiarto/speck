---
id: DES-QUERIES
status: active
satisfies: [REQ-DERIVED-009@1, REQ-TRACE-001@1, REQ-TRACE-002@2, REQ-TRACE-003@1, REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-008@1, REQ-PARSE-006@1]
decisions: [ADR-0003]
code: [src/speck/queries.py]
---
# Queries

## Responsibility

Read-only questions over a `Repo`: trace, context, matrix, impact and the index
export. Returns data; the commands decide how to print it.

## Interface

- `trace(repo, id) -> Trace` (item, children, outgoing links, incoming links).
- `context(repo, ids, read_text) -> str`: Markdown bundle. Sections are cut from the
  defining file, from the heading to the next heading of the same or higher level.
  Related items are linked designs, decisions, conventions, qualities and goals;
  a goal also counts when the capability file's front matter `serves` it
  (`file_goal_ids`).
  For a derived requirement, the sections of the items its `from` names are
  included too, whatever their kind (REQ-DERIVED-009).
- `matrix(repo) -> list[MatrixRow]`.
- `impact(repo, change_id, config) -> list[ImpactEntry]`, ordered designs, data,
  logic, interface, other code, tests, then doc pages (REQ-CHANGE-002,
  REQ-CHANGE-008).
- `index_records(repo) -> Iterator[dict]`.
