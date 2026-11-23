# Tasks: speck-review skill

This change adds a skill and documents; no Python code changes.

## Decisions
- [x] ADR-0008: fresh-context reviews use the EGM plugin, required by speck-review only

## Skill
- [x] `skills/speck-review/SKILL.md`: step 0 EGM check, bundle, deterministic checks, goldfish review, findings as questions
- [x] Gate checklists: `references/gate-spec.md`, `gate-design.md`, `gate-code.md`
- [x] EGM adapter in one file: `references/goldfish-egm.md`; `scripts/check-egm.sh`
- [x] `speck-guide`, `speck-design`, `speck-change` point to the review gates

## Install and docs
- [x] README: skill table, EGM install; `just install` notes a missing EGM

## Proposals
- [x] Draft REQ-LOOP-012: the loop builds only reviewed changes (not built)
