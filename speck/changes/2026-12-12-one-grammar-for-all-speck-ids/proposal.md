---
id: CHG-2026-12-12-one-grammar-for-all-speck-ids
status: approved         # draft | approved | in-progress | done | dropped
adds: []
modifies: [REQ-PARSE-001, REQ-DERIVED-001, REQ-DERIVED-011, REQ-CHANGE-004]
removes: []
decisions: [ADR-0019]
---
# One grammar for all speck IDs

## Why

IDs come in five shapes today, and the lowercase design slug is the one most likely
to match ordinary text. One grammar (ADR-0019) is easier to learn and to find in
any file.

## What changes

- Designs are `DES-PARSER` (multi-word: `DES-DOMAIN_MODEL`), their derived
  requirements `DES-PARSER-002`, changes `CHG-<NAME>-<YYYYMMDD>`. Other kinds keep
  their shape; capability and convention names may now hold `_`.
- The old shapes (`DES-parser`, `DES-parser.R2`, `CHG-2026-11-22-...`) are no
  longer IDs.
- `speck-new design`, `derived` and `change` create the new shapes; filenames and
  change folders stay kebab-case and date first.
- Every existing ID in the repo is renamed in one commit, by script.

## Out of scope

- Renaming files or folders.
- A check that warns about old shapes: once they are no longer IDs, a search
  confirms none is left.

## Risks and open questions

- Git commit messages keep the old IDs.
- Skills installed outside the repo keep the old shapes until reinstalled.
