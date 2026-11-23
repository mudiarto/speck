---
id: DES-model
status: active
satisfies: [REQ-PARSE-005@1, REQ-LOOP-007@1]
decisions: [ADR-0001, ADR-0003]
code: [src/speck/model.py, src/speck/config.py]
---
# Model and configuration

## Responsibility

Holds the domain types from DES-domain-model and the ID grammar. Has no I/O except
`config.py` reading `speck.toml`. Imports nothing else from speck (CONV-CODE-001).

## Interface

- `Kind`: enum of item kinds; `kind_of(id) -> Kind | None`.
- `parent_id_of(id)`: `REQ-X-001.2 -> REQ-X-001`, `TP-0001.3 -> TP-0001`.
- `split_pin("REQ-X-001@3") -> ("REQ-X-001", 3)`.
- `ID_PATTERN`: one regex that finds any speck ID, with an optional `@rev`.
- Frozen dataclasses `Source`, `Item`, `Link`, `Marker`, `Finding`, and `Repo`
  with lookups `item(id)`, `links_to(id)`, `links_from(id)`, `children(id)`,
  `current_rev(id)`.
- `Config` and `load_config(root)`: spec folder, code globs, test globs, layer
  globs (data, logic, interface), and `loop: LoopConfig` from the `[loop]` table
  (`agent`, `verify`, `max_iterations`, `max_attempts`, `approve`; REQ-LOOP-007).
- `Marker.item_id`: the parser records which item's section holds a marker, so a
  question can block exactly that item (REQ-LOOP-002).

## Data model

See DES-domain-model. `Repo` keeps every definition location per ID, so duplicate
IDs can be reported instead of silently overwritten.

## Trade-offs and limits

- IDs are matched by regex, so a word like `REQ-FOO-1` (too few digits) is not an
  ID at all and is ignored rather than reported.
