---
id: ADR-0019
status: accepted
date: 2026-12-12
area: tech
affects: [REQ-PARSE-001, REQ-DERIVED-001, REQ-DERIVED-011, REQ-CHANGE-004, DES-MODEL, DES-PARSER, DES-SCAFFOLD]
---
# One grammar for all speck IDs

## Context and problem

speck IDs grew one kind at a time and now come in five shapes: `REQ-PARSE-004.1`,
`ADR-0001`, `DES-parser` (lowercase slug), `DES-parser.R2` (a letter inside the
number) and `CHG-2026-11-22-speck-v0-1` (date first, hyphens inside the name).
People must learn each shape, tools need one regex per kind, and the lowercase
design slug is the shape most likely to match ordinary text, which matters for an
editor integration that finds IDs in any file (see `ideas/speck-lsp/` on the
ideas branch). ADR-0010 chose the lowercase design slug. Should every ID follow
one grammar instead?

## Decision drivers

- One shape that people and agents learn once and recognise on sight.
- IDs are found by pattern in any file (code, comments, Markdown), so the shape
  must rarely match ordinary text.
- `-` should only separate an ID's parts, so a tool can split an ID without
  knowing its kind.
- No file renames: paths are linked from docs, `speck.toml` and skills, and kebab-case
  filenames are the owner's convention.
- The rename is a one-time cost; IDs then stay stable for life (ADR-0001).

## Options

- A. **Keep today's shapes** (ADR-0010, I1). Good: no rename. Bad: five shapes;
  the lowercase `DES-<slug>` is the weakest shape to find in free text.
- B. **One grammar, `KIND[-NAME][-NUMBERS][@VERSION]`**, NAME and NUMBERS each
  optional but at least one present; NAME is uppercase with `_` between words;
  NUMBERS are digits and dots. Good: one shape, `-` is only a separator, all
  uppercase. Bad: about 890 ID occurrences change in one rename; change IDs
  get long.
- C. **Like B, but every ID must have a NAME** (`ADR-TECH-0001`, `GOAL-?-001`).
  Good: one fixed shape. Bad: ADRs, goals, qualities and test plans have no natural
  group, so a NAME would be invented and existing numbers would change for nothing.
- D. **Like B, but NUMBERS may hold letters** (`DES-PARSER-R2`). Good: a letter
  can mark what kind of child an item is. Bad: a third part could then be either a
  NAME or a NUMBERS, so a tool must know the kind to split an ID; and IDs made of
  letters match ordinary text more often (`TP-LINK`). The kind prefix and the
  position already say what an item is.

## Decision

Chosen: **B**, agreed with the user on 2026-12-12.

Grammar (case sensitive):

```text
ID       = KIND [ "-" NAME ] [ "-" NUMBERS ] [ "@" VERSION ]   ; NAME or NUMBERS present
KIND     = one of REQ QUAL GOAL CONV ADR DES CHG TP
NAME     = [A-Z] [A-Z0-9_]*            ; words joined by "_"
NUMBERS  = [0-9]+ ( "." [0-9]+ )*      ; "." introduces a child item
VERSION  = [0-9]+
```

Each kind allows only some shapes, so an ID-shaped word that is not a speck ID
(such as `ADR-FOO`) is not matched:

| Kind | Shape | Example | Was |
| --- | --- | --- | --- |
| Requirement, scenario | NAME-NUMBERS | `REQ-PARSE-004.1` | same |
| Convention | NAME-NUMBERS | `CONV-CODE-001` | same |
| Design | NAME | `DES-PARSER`, `DES-DOMAIN_MODEL` | `DES-parser`, `DES-domain-model` |
| Derived requirement | NAME-NUMBERS | `DES-PARSER-002` | `DES-parser.R2` |
| Decision, goal, quality | NUMBERS | `ADR-0001`, `GOAL-001`, `QUAL-001` | same |
| Test plan, test case | NUMBERS | `TP-0001.1` | same |
| Change | NAME-NUMBERS (date) | `CHG-SPECK_V0_1-20261122` | `CHG-2026-11-22-speck-v0-1` |

- A derived requirement keeps its number: `DES-parser.R2` becomes
  `DES-PARSER-002`, never renumbered (REQ-DERIVED-007). Three digits, like
  requirements.
- A change keeps its date so two branches never pick the same ID; it moves to
  the end so the date is the NUMBERS part.
- **Filenames do not change.** IDs come from front matter or headings, never from
  the path. New files keep kebab-case: the NAME lowercased with `_` turned into
  `-` (`DES-DOMAIN_MODEL` is `domain-model.md`). Change folders stay date first
  (`2026-11-22-speck-v0-1/`) so they still sort by date.
- This replaces ADR-0010's ID form (I1). Its folder and file layout (P1, S2) stands.

## Consequences

- Good: one grammar; every ID is uppercase and splits on `-` without knowing its kind.
- Good: a design's rules number like a capability's requirements; `.n` always
  means a child item (scenario, test case).
- Good: no file moves, no broken links.
- Bad: about 890 occurrences of DES, derived and change IDs change, and the rename
  must cover finished changes too, because `dangling-link` does not skip history.
  It is done in one commit from an old-to-new table, by script.
- Bad: change IDs get long and uppercase (`CHG-RENAME_SPECK_PICK_TO_SPECK_BROWSE-20261125`).
- Bad: git commit messages keep the old IDs.

## Confirmation

- `ID_PATTERN` and the kind table in `model.py` accept exactly the shapes above;
  doctests cover each kind and reject `ADR-FOO`, `DES-parser` and `DES-PARSER.R2`.
- `speck-new` creates IDs in the new shapes and kebab-case filenames.
- After the rename, `speck-check --strict` passes and a repo-wide search for the
  old shapes finds nothing outside git history.
