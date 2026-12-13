# Tasks: Sorted IDs

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `model.KIND_ORDER`, `id_sort_key`, `kind_prefix` (REQ-CHECK-016)
- [x] `parse.tag_blocks`, `front_matter_lists`, `is_unsorted`, `find_unsorted_ids`; `Repo.unsorted_ids` and `Repo.spec_files` filled by `build_repo`

## Logic
- [x] `unsorted-ids` warning rule (REQ-CHECK-016.1-.5)
- [x] `fmt.py`: `format_block`, `format_tags`, `format_front_matter`, `format_metadata`, `plan_format` (REQ-CHANGE-009)
- [x] `parse.metadata_values` and `ParsedFile.metadata_lines`: link values on status lines and field bullets (REQ-CHECK-016.6, REQ-CHANGE-009.7)

## Interface
- [x] `speck-fmt [--write]` command, console script and `speck fmt` recipe (REQ-CHANGE-009.1-.6)
- [x] DES-FORMATTER; DES-PARSER, DES-RULES, DES-MODEL; CONV-CODE-001 lists `fmt`; CONV-CODE-008
- [x] This repo formatted with `speck-fmt --write`
- [x] Docs: checks, commands, ids, settings; AGENTS.md, init AGENTS.md template, speck-change skill
