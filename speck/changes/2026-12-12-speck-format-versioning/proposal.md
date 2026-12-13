---
id: CHG-SPECK_FORMAT_VERSIONING-20261212
status: done         # draft | approved | in-progress | done | dropped
adds: [REQ-CHECK-014, REQ-PARSE-009]
modifies: []
removes: []
decisions: [ADR-0020]
---
# Speck format versioning

## Why

ADR-0019 changed the ID format. Repos that used speck before it now fail
`speck-check` with hundreds of dangling links and no hint why. Repos need to say
which format they use, and an agent needs a guide to migrate them.

## What changes

- `speck.toml` gets `format = "0.2"` in `[speck]`; a missing key means `0.1`.
  `speck-init` writes the current format.
- `speck-check` reports one error and stops when the format does not match:
  `format-outdated` (points to the `speck-migrate` skill) or `format-newer`.
- New skill `speck-migrate`: how to run a migration, step by step, with stop-and-ask
  points; one guide per format step, starting with `0.1-to-0.2.md`, and a helper
  script that renames IDs from a list.
- CONV-CODE-007: every format change bumps the version and adds a guide.
- The `AGENTS.md` written by `speck-init` names the skill.

## Out of scope

- A `speck-migrate` command (ADR-0020, option B).
- Migrating other branches of a repo; the guide tells the user what to do.

## Risks and open questions

- Repos and test fixtures without `speck.toml` now fail `speck-check` until they
  set `format`; that is the intended signal.
