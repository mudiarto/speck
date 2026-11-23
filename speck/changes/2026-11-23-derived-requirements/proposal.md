---
id: CHG-2026-11-23-derived-requirements
status: draft
adds: [REQ-DERIVED-001, REQ-DERIVED-002, REQ-DERIVED-003, REQ-DERIVED-004, REQ-DERIVED-005, REQ-DERIVED-006, REQ-DERIVED-007, REQ-DERIVED-008, REQ-DERIVED-009, REQ-DERIVED-010, REQ-DERIVED-011, REQ-DERIVED-012]
modifies: []
removes: []
decisions: [ADR-0008, ADR-0009, ADR-0010]
---
# Derived requirements

## Why

Designing and building uncover rules the user never stated but the code must
keep: limits, formats, ordering, error handling. Today they are prose inside a
design. Nothing tests them by name, and when one changes nothing marks the code
and tests that relied on it. The user wants each such rule tracked like a
requirement, so a changed rule turns into a to-do list (GOAL-004) and the docs
keep agreeing with the code (GOAL-002), without crowding the main spec
(ADR-0008).

## What changes

- New item kind **derived requirement**: a heading `DES-<design>.R<n>: <title>`
  in any file of its design's folder. The ID names its parent, so
  `rg 'DES-store\.R'` finds all of a design's rules wherever they are written.
- Its own `rev`, read from the usual status line; code and tests pin it
  (`implements: DES-store.R1@2`, `verifies: DES-store.R1@2`), so the existing
  stale-pin check and `speck-impact` work on it unchanged.
- A `from` link up to the requirement, scenario, quality or decision it serves;
  `speck-check` reports one without it (`untraced-derived`), one whose design
  is missing (`orphan-derived`), one not built or not verified, and one that
  another design relies on (`promote-candidate`).
- Replacement keeps the old number: `status: superseded` with `superseded-by`.
- `speck-trace`, `speck-context`, `speck-inbox`, `speck-accept` and `speck-new`
  know the new kind; `speck-new design` creates a folder with `index.md`.
- Skills: `speck-design` writes derived requirements while designing;
  `speck-architect`, `speck-loop` and `speck-explainer` mention them.

## Out of scope

- Scenarios under a derived requirement (`DES-store.R1.1`). A derived
  requirement is small enough for tests to verify it directly. Revisit if they
  grow.
- Derived requirements in the loop's requirement state (REQ-LOOP-001). A changed
  derived requirement reaches the loop through `speck-impact --write`, which
  puts its stale pins into the change's tasks.
- Detecting "visible to the user" for promotion. speck can only see sharing;
  the user and the reviewer judge visibility.

## Risks and open questions

- ADR-0009 (open): status line versus attributes at the end of the heading, and
  `superseded-by` versus `supersedes`. The scenarios use the recommended status
  line and `superseded-by`.
- ADR-0010 (open): design ID form and folder location. The scenarios use the
  recommended `DES-<slug>` in `speck/architecture/components/<slug>/index.md`.
- REQ-DERIVED-010 asks whether the build agent may write active derived
  requirements without approval.
- Moving speck's own designs into folders touches every design file once.
