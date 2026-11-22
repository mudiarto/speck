---
id: DES-scaffold
status: active
satisfies: [REQ-CHANGE-003@1, REQ-CHANGE-004@1, REQ-CHANGE-005@1]
code: [src/speck/scaffold.py, src/speck/templates/]
---
# Scaffolding

## Responsibility

Plans file writes from templates. Planning is pure: it returns `PlannedWrite`
records (path, action, content). Only `apply_writes` touches the disk, so
`--dry-run` is the same code path minus one call.

## Interface

- `next_requirement_id(repo, capability)`, `next_number(repo, kind)`.
- `plan_new_requirement`, `plan_new_adr`, `plan_new_change`, `plan_new_test_plan`,
  `plan_init`, `plan_impact_tasks` -> `list[PlannedWrite]`.
- `apply_writes(root, writes)`: `create` refuses to overwrite; `append` adds to the end.

## Data model

Templates are Markdown files shipped in the package, filled with `str.format`-style
`{placeholders}`.
