---
id: CHG-2026-11-25-agree-on-an-end-to-end-test-mechanism
status: done      # draft | approved | in-progress | done | dropped
adds: []
modifies: []
removes: []
decisions: [ADR-0017]
---
# Agree on an end-to-end test mechanism

## Why

No skill asks how an agent proves that the product works for its user end to
end, so agents improvise or skip it. The mechanism depends on the app shape
(browser, containers, terminal, API) and is expensive to change late.

## What changes

- `speck-guide` asks how the product will be proven to work and opens an ADR.
- `speck-architect` researches the options for the app shape, recommends one,
  gets the user's agreement and records a `CONV-TEST-*` convention.
- `speck-design` ends every brief with an end-to-end task that uses it; the
  design gate checks for it.
- `speck-tester` runs it, and reports a missing tool instead of skipping.

## Out of scope

- A `speck-check` rule that warns when no end-to-end convention exists
  (ADR-0017 option C, later).
- speck's own end-to-end rule, CONV-TEST-001, stays as it is.

## Risks and open questions

- Nothing enforces it yet; review catches a missing end-to-end task.
