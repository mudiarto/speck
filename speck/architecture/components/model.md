---
id: DES-MODEL
status: active
satisfies: [REQ-CHECK-013@1, REQ-CHECK-016@1, REQ-DERIVED-001@2, REQ-DERIVED-002@1, REQ-LOOP-007@1, REQ-LOOP-012@2, REQ-PARSE-005@1, REQ-PARSE-009@1, REQ-PARSE-010@1]
decisions: [ADR-0001, ADR-0003, ADR-0020]
code: [src/speck/model.py, src/speck/config.py]
---
# Model and configuration

## Responsibility

Holds the domain types from DES-DOMAIN_MODEL and the ID grammar. Has no I/O except
`config.py` reading `speck.toml`. Imports nothing else from speck (CONV-CODE-001).

## Interface

- `Kind`: enum of item kinds; `kind_of(id) -> Kind | None`.
- `parent_id_of(id)`: `REQ-X-001.2 -> REQ-X-001`, `TP-0001.3 -> TP-0001`,
  `DES-STORE-001 -> DES-STORE` (a derived ID minus its last `-NNN`).
- `owner_id_of(id)`: the item whose revision and status a pin or block uses: the
  parent for scenarios and test cases, the ID itself for everything else,
  including derived requirements.
- `split_pin("REQ-X-001@3") -> ("REQ-X-001", 3)`.
- `id_sort_key(reference)` and `KIND_ORDER`: ID order for sorted tags and lists
  (REQ-CHECK-016); `kind_prefix(reference)` gives the KIND part.
- `ID_PATTERN`: one regex that finds any speck ID, with an optional `@rev`. Every
  kind follows the grammar of ADR-0019, `KIND[-NAME][-NUMBERS]`, and each kind
  allows only its own shapes (see the table in DES-DOMAIN_MODEL).
- Frozen dataclasses `Source`, `Item`, `Link`, `Marker`, `Finding`, and `Repo`
  with lookups `item(id)`, `links_to(id)`, `links_from(id)`, `children(id)`,
  `current_rev(id)`.
- `Config` and `load_config(root)`: spec folder, code globs, test globs, doc
  globs (`docs`, default `docs/**/*.md`; REQ-PARSE-010),
  `tag_line_length` (None unless set; REQ-CHECK-013), `format` (a `<major>.<minor>`
  string, `LEGACY_FORMAT` `0.1` when unset; `FORMAT` is what speck reads and
  `format_key` compares versions as numbers; REQ-PARSE-009, ADR-0020), layer
  globs (data, logic, interface), and `loop: LoopConfig` from the `[loop]` table
  (`agent`, `verify`, `max_iterations`, `max_attempts`, `approve`, `review`; REQ-LOOP-007, REQ-LOOP-012). `review` is a
  tuple of gate names, each `design` or `code`; any other name is a `ValueError`.
- `Marker.item_id`: the parser records which item's section holds a marker, so a
  question can block exactly that item (REQ-LOOP-002).

## Data model

See DES-DOMAIN_MODEL. `Repo` keeps every definition location per ID, so duplicate
IDs can be reported instead of silently overwritten.

## Derived requirements

### DES-MODEL-001: A derived ID is never read as its design
`status: active` | `rev: 1` | `from: REQ-DERIVED-001@2`

Wherever an ID can appear (headings, prose, tags, front matter), `DES-STORE-001`
is one ID of kind derived. No link to `DES-STORE` is recorded for it, so a
mention of a rule never counts as a mention of its whole design.

## Trade-offs and limits

- IDs are matched by regex, so a word like `REQ-FOO-1` (too few digits) is not an
  ID at all and is ignored rather than reported. The same holds for the shapes
  ADR-0019 retired (`DES-PARSER`, `DES-PARSER-002`): they are plain text now.
