# Tasks: Docs as code

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `model.DOCUMENTS` relation and `Repo.doc_files` (REQ-PARSE-010)
- [x] `Config.doc_globs` from `[speck] docs`, default `docs/**/*.md` (REQ-PARSE-010.3)
- [x] `parse_source` takes the tag pattern; `build_repo` reads only `documents:` in doc files and skips spec, code and test files (REQ-PARSE-010.1-.2)

## Logic
- [x] `stale-doc` warning rule; `stale-pin` skips `documents` links (REQ-CHECK-015.1-.2)
- [x] `impact` puts doc files in layer `doc`, after tests (REQ-CHANGE-008.1)

## Interface
- [x] None; `speck-check` and `speck-impact` report the new rule and layer as is
- [x] Designs: DES-PARSER, DES-RULES, DES-QUERIES, DES-MODEL, domain model
- [x] CONV-DOC-001 and CONV-DOC-002 in `speck/conventions/doc.md`
- [x] Agent rules: `AGENTS.md`, init `AGENTS.md` and `speck.toml` templates, `speck-change` skill
- [x] `docs/`: README, why, install, ids, workflow, commands, checks, skills, settings, formats, each with `documents:` pins
- [x] Root README trimmed to an intro, a quick install and links into `docs/`; `speck.toml` sets `docs`
