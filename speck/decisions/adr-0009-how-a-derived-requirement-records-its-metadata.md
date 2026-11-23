---
id: ADR-0009
status: open
date: 2026-11-23
area: tech
affects: [REQ-DERIVED-002, REQ-DERIVED-007]
---
# How a derived requirement records its revision, origin and replacement

## Context and problem

A derived requirement (ADR-0008) needs a revision, a link up to what it comes
from, a status, and a way to say "this one replaced that one". Several can sit in
one design file, so the metadata must stay attached to its own heading. Where
should it go?

## Decision drivers

- Readable on GitHub and in a plain editor (principle 2: readable first).
- One way to write metadata for every heading-defined item, so people and
  agents learn it once.
- speck already parses it, or the parser change is small.
- Heading anchors on GitHub stay stable, so links to a section keep working.

## Options

- A. **The status line requirements already use.** The first non-empty line
  after the heading holds backticked pairs:

  ```markdown
  ### DES-store.R1: Cache expires after 5 minutes
  `status: active` · `rev: 2` · `from: REQ-TASK-007`
  ```

  Good: same as `REQ-*`, `QUAL-*` and `CONV-*` items (REQ-PARSE-002), so the parser,
  `speck-accept` and the skills already handle it; renders as a neat grey line.
  Bad: two lines per item instead of one.

- B. **Attributes at the end of the heading**, in the curly-brace style of
  Pandoc's `header_attributes` and the markdown-it-py `attrs` plugin:

  ```markdown
  ### DES-store.R1: Cache expires after 5 minutes {rev=2 from=REQ-TASK-007}
  ```

  Good: one line; a known syntax in some renderers. Bad: GitHub does not support
  it, so the braces show in the title and become part of the heading anchor,
  which changes every time `rev` goes up. A second metadata style beside the
  status line.

- C. **Go-struct-tag style at the end of the heading** (the user's first idea):

  ```markdown
  ### DES-store.R1: Cache expires after 5 minutes `rev:"2" from:"REQ-TASK-007"`
  ```

  Good: one line; inline code keeps it visually apart. Bad: the same anchor
  problem as B, and a third syntax.

For replacement, two sub-options:

- R1. **`superseded-by` on the old item** (what requirements already do): the
  old one gets `status: superseded` · `superseded-by: DES-store.R3`, and
  REQ-CHECK-003 already reports any code or test still linked to it.
- R2. **`supersedes` on the new item.** Reads naturally where you write the new
  rule, but the old item's status must still change, so the fact is written
  twice, and the checks need a new relation.

Recommended: **A with R1.** It reuses everything speck already has, so derived
requirements cost almost no new parser or check code, and a reader who knows how
a requirement looks already knows how a derived requirement looks. The anchor
problem in B and C would break links into designs every time a rule changes.

## Decision

<Open: waiting for the user.>

## Consequences

<Filled in when decided.>

## Confirmation

<Filled in when decided.>

## Sources

- Pandoc manual, extension `header_attributes`: https://pandoc.org/MANUAL.html#extension-header_attributes
- mdit-py-plugins, attributes plugin: https://mdit-py-plugins.readthedocs.io/en/latest/#attributes
- Go language specification, struct tags: https://go.dev/ref/spec#Struct_types
