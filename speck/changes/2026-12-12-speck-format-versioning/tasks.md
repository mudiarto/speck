# Tasks: Speck format versioning

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `config.FORMAT`, `LEGACY_FORMAT`, `format_key`; `Config.format` from `[speck] format`, validated as `<major>.<minor>` (REQ-PARSE-009)
- [x] `speck-init` template `speck.toml` writes `format = "0.2"`; this repo sets it too

## Logic
- [x] `rules.format_mismatch`: `format-outdated` / `format-newer` (REQ-CHECK-014)

## Interface
- [x] `speck-check` reports the mismatch alone and runs no other rule
- [x] Init `AGENTS.md` names `speck-migrate`; README lists the skill and explains format versions
- [x] Skill `speck-migrate`: SKILL.md, `migrations/0.1-to-0.2.md`, `scripts/map_0_1_to_0_2.py`, `scripts/rename_ids.py`
- [x] Tried the guide on this repo at `cec8b82` (format 0.1): one `format-outdated` before; 463 IDs renamed; after, 0 errors and 1 warning (`wrapped-tag`, a wrapped tag already in that commit)
