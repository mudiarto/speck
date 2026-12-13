---
id: DES-SCAFFOLD
status: active
satisfies: [REQ-CHANGE-003@1, REQ-CHANGE-004@3, REQ-CHANGE-005@1, REQ-CHANGE-006@1, REQ-LOOP-004@2, REQ-LOOP-010@1, REQ-CHANGE-007@1, QUAL-003@2, REQ-DERIVED-010@1, REQ-DERIVED-011@2, REQ-DERIVED-012@1]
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
- `plan_new_design` writes one file `components/<slug>.md` and never a folder
  (REQ-DERIVED-012, ADR-0010). The ID is `DES-` and the title as a NAME: upper
  case, words joined by `_`; the slug is the same words, lower case, joined by `-`
  (REQ-CHANGE-004, ADR-0019).
- `plan_new_change` names the folder `<YYYY-MM-DD>-<slug>` and the ID
  `CHG-<NAME>-<YYYYMMDD>`, so folders sort by date and IDs follow ADR-0019.
- `plan_new_convention` appends to the file that already defines the area's
  conventions, and creates `conventions/<area>.md` only for a new area
  (REQ-CHANGE-004.6), as `plan_new_requirement` does for capabilities.
- `plan_new_derived(repo, config, design_id, title) -> (list[PlannedWrite], str | None)`:
  appends the next `DES-<NAME>-<NNN>` to the design's own file; the number counts
  every definition, removed ones too (REQ-DERIVED-011). The second value is a
  refusal message.
- `plan_accept(repo, read_text, ids) -> (list[PlannedWrite], list[str])`: one
  line per named ID, chosen by its kind (REQ-LOOP-004): a draft heading item's
  status line becomes `status: active` (derived requirements too,
  REQ-DERIVED-010); a draft change's front matter becomes `status: approved`; an
  accepted decision with `decided-by: agent` becomes `decided-by: user`
  (ADR-0018). Front-matter edits change only the value, so a trailing comment
  stays (QUAL-003). Returns the IDs it refused (unknown, not in an acceptable
  state, or another kind). Any refusal means no writes.
- `plan_mark_stuck(read_text, change, task) -> list[PlannedWrite]`: adds the task's
  text to the `stuck:` list in the change's front matter (REQ-LOOP-010).
- `plan_close_change(read_text, change) -> (list[PlannedWrite], str | None)`: sets
  `status: done` on the `status:` line of the change's front matter, keeping any
  trailing comment and every other line. The second value is a refusal: already
  done, or no front matter or `status:` line (REQ-CHANGE-007).
- `apply_writes(root, writes)`: `create` refuses to overwrite; `append` adds to the
  end; `update` replaces a file whose plan changed only metadata: a status line or
  front matter (QUAL-003).

## Data model

Templates are Markdown files shipped in the package, filled with `string.Template`
`$placeholders`. `Config.template_dir` names the user's personal template folder
(REQ-CHANGE-006); a file there replaces the built-in template with the same
relative path. The commands set it from the environment
(`config.personal_template_dir`), so planning stays free of environment reads.

## Derived requirements

### DES-SCAFFOLD-001: An unknown design gets no derived requirement
`status: active` | `rev: 1` | `from: REQ-DERIVED-011@2`

`speck-new derived` with an ID that is not a defined design writes nothing,
says why on stderr and exits 1, so a typo never creates a heading no design owns.

### DES-SCAFFOLD-002: Added status pairs use the pipe separator
`status: active` | `rev: 1` | `from: ADR-0009`

When speck adds a pair to an existing status line (a raised `rev`), it joins it
with ` | `, and templates write ` | ` between pairs.
