# Tasks: One grammar for all speck IDs

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Design
- [ ] DES-model, DES-parser, DES-scaffold, DES-domain-model: describe the new shapes (ADR-0019)

## Data
- [ ] `model.py`: kind patterns for the new shapes; `parent_id_of` for `DES-X-NNN` (REQ-PARSE-001, REQ-DERIVED-001)

## Logic
- [ ] `scaffold.py`: design ID from title, derived `-NNN`, change `CHG-<NAME>-<YYYYMMDD>`, kebab-case paths (REQ-CHANGE-004, REQ-DERIVED-011)

## Interface
- [ ] `commands/done.py`: find a change folder from the new ID (REQ-CHANGE-007)
- [ ] `commands/new.py`: help text examples

## Rename
- [ ] Rename every old-shape ID in the repo in one pass (except ADR-0010 and ADR-0019, which describe the old shapes)
- [ ] Rewrite text that describes the old shapes: skills, agents, templates, README, AGENTS.md, ADR-0008, ADR-0009

## Tests
- [ ] Tests for REQ-PARSE-001.4, REQ-PARSE-001.5, REQ-CHANGE-004.4, REQ-CHANGE-004.5; re-pin everything stale
