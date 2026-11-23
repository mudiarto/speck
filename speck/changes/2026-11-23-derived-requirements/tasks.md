# Tasks: Derived requirements

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

Wait for ADR-0009 and ADR-0010 to be decided and the REQ-DERIVED requirements to
be accepted before building.

## Design
- [ ] DES-domain-model: new kind `derived` (pattern, statuses, parent from the ID), `from` relation now also on derived requirements (REQ-DERIVED-001, REQ-DERIVED-002, REQ-DERIVED-003)
- [ ] DES-parser, DES-rules, DES-queries, DES-progress, DES-scaffold satisfy the new requirements; new rule names in the DES-rules table
- [ ] Move each design under `speck/architecture/components/` into `<slug>/index.md` as ADR-0010 decides (REQ-DERIVED-012)

## Data
- [ ] `Kind.DERIVED` and its ID pattern, tried before `DES-<slug>` so a derived ID is never read as its design (REQ-DERIVED-001)
- [ ] `parent_id_of` returns the design for a derived ID (REQ-DERIVED-001)
- [ ] Parser reads a derived requirement's status line, `rev` and `from` like a requirement's (REQ-DERIVED-002)

## Logic
- [ ] Rules `untraced-derived`, `orphan-derived`, `not-built`, `incomplete-supersede`, `promote-candidate`; `not-verified` and `retired-link` cover derived requirements (REQ-DERIVED-003 to REQ-DERIVED-008)
- [ ] Trace children and context origin (REQ-DERIVED-009)
- [ ] Inbox lists draft derived requirements; accept handles them (REQ-DERIVED-010)
- [ ] `scaffold.plan_new_derived` and the folder form of `plan_new_design` (REQ-DERIVED-011, REQ-DERIVED-012)

## Interface
- [ ] `speck-new derived <design ID> "<title>"` and its help text
- [ ] Templates: design `index.md` with a "Derived requirements" section and one example in a comment
- [ ] Skills: `speck-design` writes derived requirements; `speck-architect`, `speck-loop`, `speck-explainer` mention them

## Tests
- [ ] One test per scenario of REQ-DERIVED-001 to REQ-DERIVED-012
