---
id: ADR-0009
status: accepted
date: 2026-11-23
area: tech
affects: [REQ-DERIVED-002, REQ-DERIVED-007, REQ-PARSE-002]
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
  ### DES-STORE-001: Cache expires after 5 minutes
  `status: active` · `rev: 2` · `from: REQ-TASK-007`
  ```

  Good: same as `REQ-*`, `QUAL-*` and `CONV-*` items (REQ-PARSE-002), so the parser,
  `speck-accept` and the skills already handle it; renders as a neat grey line.
  Bad: two lines per item instead of one.

- B. **Attributes at the end of the heading**, in the curly-brace style of
  Pandoc's `header_attributes` and the markdown-it-py `attrs` plugin:

  ```markdown
  ### DES-STORE-001: Cache expires after 5 minutes {rev=2 from=REQ-TASK-007}
  ```

  Good: one line; a known syntax in some renderers. Bad: GitHub does not support
  it, so the braces show in the title and become part of the heading anchor,
  which changes every time `rev` goes up. A second metadata style beside the
  status line.

- C. **Go-struct-tag style at the end of the heading** (the user's first idea):

  ```markdown
  ### DES-STORE-001: Cache expires after 5 minutes `rev:"2" from:"REQ-TASK-007"`
  ```

  Good: one line; inline code keeps it visually apart. Bad: the same anchor
  problem as B, and a third syntax.

For replacement, two sub-options:

- R1. **`superseded-by` on the old item** (what requirements already do): the
  old one gets `status: superseded` · `superseded-by: DES-STORE-003`, and
  REQ-CHECK-003 already reports any code or test still linked to it.
- R2. **`supersedes` on the new item.** Reads naturally where you write the new
  rule, but the old item's status must still change, so the fact is written
  twice, and the checks need a new relation.

Recommended: **A with R1.** It reuses everything speck already has, so derived
requirements cost almost no new parser or check code, and a reader who knows how
a requirement looks already knows how a derived requirement looks. The anchor
problem in B and C would break links into designs every time a rule changes.

## Separator between pairs

The user asked (2026-11-24) for something easier to type than `·`. There is no
shared standard for "several key-value pairs on one line of Markdown". The
nearest conventions separate pairs with a space: Go struct tags
(`json:"id" db:"task_id"`) and Pandoc attributes (`{#id .class key=value}`).
YAML flow mappings use commas inside braces. speck already reads only the
backticked pairs and ignores whatever lies between them, so any separator
works today. `:` is not a good separator because it already splits each key
from its value.

## Decision

Chosen: **A with R1**, agreed with the user on 2026-11-24. A derived requirement
uses the same status line as a requirement, and a replaced one gets
`status: superseded` with `superseded-by`.

Separator: write ` | ` between pairs, because it is on every keyboard. A plain
space and the older `·` keep working and existing files are not rewritten, so
no file has to change. Templates, skills and the line `speck-accept` writes use
` | ` from now on.

```markdown
### DES-STORE-001: Cache expires after 5 minutes
`status: active` | `rev: 2` | `from: REQ-TASK-007`
```

## Consequences

- Good: no new parser syntax; one metadata style for every heading-defined item.
- Good: heading anchors never change when `rev` goes up.
- Bad: speck's own files mix `·` and ` | ` until someone tidies them, which is
  harmless because both parse the same way.

## Confirmation

Tests for REQ-PARSE-002.5, REQ-DERIVED-002 and REQ-DERIVED-007; the requirement,
convention and design templates use ` | `.

## Sources

- Pandoc manual, extension `header_attributes`: https://pandoc.org/MANUAL.html#extension-header_attributes
- mdit-py-plugins, attributes plugin: https://mdit-py-plugins.readthedocs.io/en/latest/#attributes
- Go language specification, struct tags: https://go.dev/ref/spec#Struct_types
- Go `reflect.StructTag` (the space-separated `key:"value"` convention): https://pkg.go.dev/reflect#StructTag
- YAML 1.2, flow mappings: https://yaml.org/spec/1.2.2/#742-flow-mappings
