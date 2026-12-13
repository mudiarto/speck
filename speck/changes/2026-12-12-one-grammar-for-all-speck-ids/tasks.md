# Tasks: One grammar for all speck IDs

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Design
- [x] DES-MODEL, DES-PARSER, DES-SCAFFOLD, DES-DOMAIN_MODEL: describe the new shapes (ADR-0019)

## Data
- [x] `model.py`: kind patterns for the new shapes; `parent_id_of` for `DES-X-NNN` (REQ-PARSE-001, REQ-DERIVED-001)

## Logic
- [x] `scaffold.py`: design ID from title, derived `-NNN`, change `CHG-<NAME>-<YYYYMMDD>`, kebab-case paths (REQ-CHANGE-004, REQ-DERIVED-011)

## Interface
- [x] `commands/done.py`: find a change folder from the new ID (REQ-CHANGE-007)
- [x] `commands/new.py`: help text examples

## Rename
- [x] Rename every old-shape ID in the repo in one pass (except ADR-0010 and ADR-0019, which describe the old shapes)
- [x] Rewrite text that describes the old shapes: skills, agents, templates, README, AGENTS.md, ADR-0008, ADR-0009

## Tests
- [x] Tests for REQ-PARSE-001.4, REQ-PARSE-001.5, REQ-CHANGE-004.4, REQ-CHANGE-004.5; re-pin everything stale
