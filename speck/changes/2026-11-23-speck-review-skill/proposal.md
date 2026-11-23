---
id: CHG-2026-11-23-speck-review-skill
status: done          # draft | approved | in-progress | done | dropped
adds: []
modifies: []
removes: []
decisions: [ADR-0008]
---
# speck-review skill

## Why

The flow is intent, interview, review, design brief, build. The review step was
missing: specs and designs went to the coder after only the author had read
them, and the author reads what was meant, not what was written. The user
wants three gates: is the spec the right thing, does the design meet the spec,
and does the code meet the design.

## What changes

- New skill **speck-review** with three gates, `spec`, `design` and `code`, each
  with its own checklist. It runs speck's deterministic checks first, then a
  fresh-context ("goldfish") review with the reviewer subagents of the
  Elephant-Goldfish Model (EGM) plugin (ADR-0008).
- Findings come back as questions for the user with options and a
  recommendation, written to `review-<gate>.md` in the change folder. The skill
  never edits the spec, design or code itself.
- EGM is required by speck-review only. The skill checks for it first and stops
  with the install commands; `just install` prints a note when it is missing.
- `speck-guide`, `speck-design` and `speck-change` point to the gates.
- Draft **REQ-LOOP-012**: the loop builds only reviewed changes, when
  `[loop] review` names gates. Proposed only; not built in this change.

## Out of scope

- Building REQ-LOOP-012 (waits for the user to accept or change the draft).
- Derived design requirements (`DES-xxx.R1`): a separate change specifies them.
  The design checklist already asks that they trace up to a REQ or ADR.

## Risks and open questions

- REQ-LOOP-012 is a draft: should the loop gate on `design` and `code` by
  default for new repos? Recommended: yes for `speck init`, no for existing
  repos (default empty, as drafted).
- When a review passes and the spec changes afterwards, the report is stale.
  The report records its commit; a later change could compare it.
