---
id: ADR-0010
status: accepted
date: 2026-11-24
area: tech
affects: [REQ-DERIVED-011, REQ-DERIVED-012]
---
# Design IDs and folders

## Context and problem

A design must be able to grow extra files (`models.md`, diagrams, images)
without a rename. Today speck's designs are flat files,
`speck/architecture/components/<slug>.md`, with IDs `DES-<slug>` (for example
`DES-parser`). An earlier chat used the example `DES-001/index.md`, which suggests
a numbered ID and a folder for every design. Three things to settle: the ID
form, the parent folder, and the shape of a design on disk.

## Decision drivers

- A derived requirement's ID starts with its design's ID, so the design ID shows
  up in every code and test pin (`implements: DES-parser.R2@1`).
- Kebab-case file and folder names (the user's convention).
- Small designs stay one file; few moves of existing files.
- Finding things with `rg` stays easy.

## Options

ID form:

- I1. Keep `DES-<slug>` (`DES-parser.R2`). Good: a pin says what it is about.
  Bad: a renamed component keeps its old slug.
- I2. Numbered `DES-<NNN>` (`DES-001.R2`). Good: never needs renaming, like
  `REQ-*`. Bad: a pin tells you nothing without a lookup.

Parent folder:

- P1. `speck/architecture/components/`: same tree as today.
- P2. `speck/designs/`: a new top-level folder.

Shape on disk:

- S1. Always a folder: `<slug>/index.md`. Every existing design moves.
- S2. A file `<slug>.md`, plus an optional folder `<slug>/` beside it for extra
  Markdown files and assets.
- S3. Either S1 or S2, the author's choice.

## Decision

The ID form (I1) is replaced by ADR-0019 (2026-12-12): designs are `DES-PARSER`
and their rules `DES-PARSER-002`. The folder and file layout below still stands.

Chosen: **I1, P1, S2**, agreed with the user on 2026-11-24. `DES-parser` is
`speck/architecture/components/parser.md`. When it grows, extra files go in
`speck/architecture/components/parser/`, for example `parser/models.md` or
`parser/flow.svg`. The design's own file stays the one with the front matter,
and `speck-new` appends new derived requirements to it.

Slugs are flat, one level only (agreed 2026-11-24). A part of a component gets
a hyphenated slug at the same level: `components/parser-cache.md`, its folder
`components/parser-cache/`, and IDs like `DES-parser-cache.R1`. A design is
never nested inside another design's folder, because:

- IDs stay flat and easy to grep; nested slugs would need a path inside the ID
  or a rule for joining the parts.
- Needing sub-designs usually means the component is really two components, and
  the split should be visible at the top level.
- Nesting is easy to add later and painful to remove, so start flat.

S2 is the only canonical form. S3 was rejected because two shapes for the same
thing make tools and readers check both. A stray `<slug>/index.md` with its own
front matter would define a second item, and `duplicate-id` would catch it.

Finding by ID does not need the ID in the path: `rg -l '^id: DES-parser$' speck`
finds the file, and `rg 'DES-parser\.R'` finds every derived requirement in the
file or the folder.

## Consequences

- Good: no existing design moves; small designs stay one file.
- Good: the folder sits next to its file, so related files are listed together.
- Bad: a design's content can be in two places (the file and the folder).
  `speck-trace` shows where each derived requirement lives.

## Confirmation

The `speck-architect` and `speck-design` skills state the flat-slug rule. Tests for REQ-DERIVED-011 and REQ-DERIVED-012; `speck-new design` creates only
`<slug>.md`.
