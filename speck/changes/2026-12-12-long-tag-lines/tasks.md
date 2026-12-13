# Tasks: Long tag lines

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `Config.tag_line_length` from `[speck] tag_line_length`; reject non-positive or non-integer values (REQ-CHECK-013)
- [x] `Repo.long_tags`; `parse.find_long_tags`, filled by `build_repo` only when the limit is set

## Logic
- [x] `long-tag` warning rule in `rules.py` (REQ-CHECK-013.1-.3)

## Interface
- [x] None; `speck-check` reports the new rule as is
- [x] Reword CONV-CODE-006; set `tag_line_length = 120` in this repo and split its 8 long tag lines
