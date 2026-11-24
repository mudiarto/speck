# Tasks: Derived requirements

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

Wait for the REQ-DERIVED requirements and REQ-PARSE-002.5 to be accepted before
building.

## Design
- [ ] DES-domain-model: new kind `derived` (pattern, statuses, parent from the ID), `from` relation now also on derived requirements (REQ-DERIVED-001, REQ-DERIVED-002, REQ-DERIVED-003)
- [ ] DES-parser, DES-rules, DES-queries, DES-progress, DES-scaffold satisfy the new requirements; new rule names in the DES-rules table

## Data
- [ ] `Kind.DERIVED` and its ID pattern, tried before `DES-<slug>` so a derived ID is never read as its design (REQ-DERIVED-001)
- [ ] `parent_id_of` returns the design for a derived ID (REQ-DERIVED-001)
- [ ] Parser reads a derived requirement's status line, `rev` and `from` like a requirement's (REQ-DERIVED-002)

## Logic
- [ ] Rules `untraced-derived`, `orphan-derived`, `not-built`, `incomplete-supersede`, `promote-candidate`; `not-verified` and `retired-link` cover derived requirements (REQ-DERIVED-003 to REQ-DERIVED-008)
- [ ] Trace children and context origin (REQ-DERIVED-009)
- [ ] Inbox lists draft derived requirements; accept handles them (REQ-DERIVED-010)
- [ ] `scaffold.plan_new_derived` appends to the design file; `plan_new_design` keeps writing one `<slug>.md` (REQ-DERIVED-011, REQ-DERIVED-012)

## Interface
- [ ] `speck-new derived <design ID> "<title>"` and its help text
- [ ] Templates: design file with a "Derived requirements" section and one example in a comment; requirement, convention and design templates use ` | ` between pairs (ADR-0009)
- [ ] `speck-accept` writes ` | ` when it adds a pair to a status line (ADR-0009)
- [ ] Skills: `speck-design` writes derived requirements; `speck-architect`, `speck-loop`, `speck-explainer` mention them; `speck-loop` says the agent may write active derived requirements (ADR-0008); `speck-author` shows ` | `
- [ ] Skills: `speck-design` and `speck-author` carry the "Where to stop" test from ADR-0008 (what and why, never how; two implementations; testable); `speck-architect` and `speck-design` state the flat-slug rule from ADR-0010

## Tests
- [ ] One test per scenario of REQ-DERIVED-001 to REQ-DERIVED-012, and REQ-PARSE-002.5

## Impact (2026-11-24)

Re-check each file, update it, then move its pin to the current revision.

- [x] [data] `src/speck/parse.py:6` implements REQ-PARSE-002@2 -> @3 (stale-pin)
- [x] [data] `src/speck/parse.py:252` implements REQ-PARSE-002@2 -> @3 (stale-pin)
- [x] [data] `src/speck/parse.py:302` implements REQ-PARSE-002@2 -> @3 (stale-pin)
- [x] [test] `tests/test_parse.py:47` verifies REQ-PARSE-002.1@2 -> @3 (stale-pin)
- [x] [test] `tests/test_parse.py:53` verifies REQ-PARSE-002.2@2 -> @3 (stale-pin)
- [x] [test] `tests/test_parse.py:59` verifies REQ-PARSE-002.4@2 -> @3 (stale-pin)
- [x] [spec] `speck/tests/tp-0001-parser-edge-cases.md:24` covers REQ-PARSE-002.3@2 -> @3 (stale-pin)
