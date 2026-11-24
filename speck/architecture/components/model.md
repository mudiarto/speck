---
id: DES-model
status: active
satisfies: [REQ-PARSE-005@1, REQ-LOOP-007@1, REQ-LOOP-012@2, REQ-DERIVED-001@1, REQ-DERIVED-002@1]
decisions: [ADR-0001, ADR-0003]
code: [src/speck/model.py, src/speck/config.py]
---
# Model and configuration

## Responsibility

Holds the domain types from DES-domain-model and the ID grammar. Has no I/O except
`config.py` reading `speck.toml`. Imports nothing else from speck (CONV-CODE-001).

## Interface

- `Kind`: enum of item kinds; `kind_of(id) -> Kind | None`.
- `parent_id_of(id)`: `REQ-X-001.2 -> REQ-X-001`, `TP-0001.3 -> TP-0001`,
  `DES-store.R1 -> DES-store`.
- `owner_id_of(id)`: the item whose revision and status a pin or block uses: the
  parent for scenarios and test cases, the ID itself for everything else,
  including derived requirements.
- `split_pin("REQ-X-001@3") -> ("REQ-X-001", 3)`.
- `ID_PATTERN`: one regex that finds any speck ID, with an optional `@rev`.
- Frozen dataclasses `Source`, `Item`, `Link`, `Marker`, `Finding`, and `Repo`
  with lookups `item(id)`, `links_to(id)`, `links_from(id)`, `children(id)`,
  `current_rev(id)`.
- `Config` and `load_config(root)`: spec folder, code globs, test globs, layer
  globs (data, logic, interface), and `loop: LoopConfig` from the `[loop]` table
  (`agent`, `verify`, `max_iterations`, `max_attempts`, `approve`, `review`; REQ-LOOP-007, REQ-LOOP-012). `review` is a
  tuple of gate names, each `design` or `code`; any other name is a `ValueError`.
- `Marker.item_id`: the parser records which item's section holds a marker, so a
  question can block exactly that item (REQ-LOOP-002).

## Data model

See DES-domain-model. `Repo` keeps every definition location per ID, so duplicate
IDs can be reported instead of silently overwritten.

## Derived requirements

### DES-model.R1: A derived ID is never read as its design
`status: active` | `rev: 1` | `from: REQ-DERIVED-001`

Wherever an ID can appear (headings, prose, tags, front matter), `DES-store.R1`
is one ID of kind derived. No link to `DES-store` is recorded for it, so a
mention of a rule never counts as a mention of its whole design.

## Trade-offs and limits

- IDs are matched by regex, so a word like `REQ-FOO-1` (too few digits) is not an
  ID at all and is ignored rather than reported.
