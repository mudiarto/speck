---
id: ADR-0010
status: open
date: 2026-11-23
area: tech
affects: [REQ-DERIVED-011, REQ-DERIVED-012]
---
# Design IDs and folders

## Context and problem

The user agreed that every design is a folder with an `index.md`, so a design
can grow extra files (`models.md`, diagrams, images) without a rename. Today
speck's designs are flat files, `speck/architecture/components/<slug>.md`, with
IDs `DES-<slug>` (for example `DES-parser`). The chat that agreed on folders used
the example `DES-001/index.md`, which suggests a numbered ID and a new top-level
folder. Three things to settle: the ID form, the parent folder, and the folder name.

## Decision drivers

- A derived requirement's ID starts with its design's ID, so the design ID shows
  up in every code and test pin (`implements: DES-parser.R2@1`).
- Kebab-case file and folder names (the user's convention).
- Few moves of existing files; `speck/README.md` maps folders to item kinds.
- Finding things with `rg` stays easy.

## Options

ID form:

- I1. Keep `DES-<slug>` (`DES-parser.R2`). Good: a pin says what it is about.
  Bad: a renamed component keeps its old slug.
- I2. Numbered `DES-<NNN>` (`DES-001.R2`). Good: never needs renaming, like
  `REQ-*`. Bad: a pin tells you nothing without a lookup.

Both forms already match speck's ID pattern, so this is a convention, not a
parser change.

Parent folder:

- P1. `speck/architecture/components/<name>/index.md`: same tree as today, each
  flat file becomes a folder.
- P2. `speck/designs/<name>/index.md`: a new top-level folder; `architecture/`
  keeps the overview and the domain model.

Folder name:

- N1. The slug (`parser/`): kebab-case, like every other speck path.
- N2. The ID (`DES-parser/`): the path itself is greppable by ID.

Recommended: **I1, P1, N1**, so `DES-parser` lives in
`speck/architecture/components/parser/index.md`. It keeps every existing ID and
pin, moves each design file one level down instead of across the tree, and keeps
the README's map. Finding a design by ID does not need the ID in the path:
`rg -l '^id: DES-parser$' speck` finds its index, and `rg 'DES-parser\.R'`
finds its derived requirements in any file.

## Decision

<Open: waiting for the user.>

## Consequences

<Filled in when decided.>

## Confirmation

<Filled in when decided.>
