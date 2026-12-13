---
id: ADR-0008
status: accepted
date: 2026-11-23
area: product
affects: [REQ-DERIVED-001, REQ-DERIVED-002, REQ-DERIVED-003, REQ-DERIVED-007, REQ-DERIVED-008]
---
# Design-level requirements are derived requirements of their design

## Context and problem

While designing or building, the agent finds rules the code must keep that the
user never stated: "the cache expires after 5 minutes", "IDs are compared
case-insensitively", "the index file is rewritten atomically". They are too
detailed for the main spec, which holds promises to the user. If they live only
as prose in a design, nothing tests them by name, and when one changes nothing
tells anyone which code and tests must change too. The design's git history then
drifts from the code.

## Decision drivers

- A changed rule must make the code that depends on it visibly stale, the same
  way a changed requirement does (ADR-0003).
- The main spec stays a list of promises the user cares about.
- Easy to find with `grep` or `rg`, even when a design grows into several files.
- Reuse speck's existing mechanics (IDs, `rev`, pins, `superseded-by`) instead
  of inventing new ones.

## Options

- A. Leave design-level rules as prose in the design; rely on the design's history.
- B. Write every such rule as a top-level `REQ-*` in the capability spec.
- C. Derived requirements: items inside their design with IDs
  `DES-<NAME>-<NNN>` (ADR-0019), their own `rev`, a `from` link up to the requirement,
  quality or decision they serve, and tests and code that pin them. One is
  promoted to a top-level `REQ-*` when it becomes visible to the user or shared
  by another design.

## Decision

Chosen: C, agreed with the user on 2026-11-23. A derived requirement is to its
design what a requirement is to its capability: it keeps its number for life,
its `rev` goes up when its promise changes, and older pins become stale-pin
errors. The ID names its design, so `rg 'DES-STORE-[0-9]'` finds every one of them
in any file. Where exactly the metadata is written and where design folders live
are separate questions (ADR-0009, ADR-0010).

Who writes them (agreed 2026-11-24): the build agent may add and revise active
derived requirements without asking, like the rest of a design (ADR-0007). The
aim is that almost every decision in the code traces back to an item that can be
found, reviewed and changed later. The agent writes a draft only when it is
unsure, and promoting one to a top-level `REQ-*` stays the user's call.

## Where to stop

Agreed with the user on 2026-11-24, so that derived requirements do not turn
into pseudo code. A derived requirement states **what must stay true, and why**,
never **how**.

The test: could two different correct implementations both satisfy it? If yes,
it is a requirement. If only one implementation fits, it is pseudo code, and it
belongs in the code as a `# WHY:` comment (CONV-CODE-002).

Write one when the choice:

- shows at a boundary: formats, limits, timeouts, error behaviour, ordering,
  invariants;
- was a real trade-off with a plausible alternative someone may want later;
- is something other parts depend on, or a test should lock in.

Skip it for algorithm steps, internal structure, naming, and library choices
with no visible effect. A library choice that matters is an ADR instead.

Every derived requirement must be testable: if no test can check it, it is not
one.

## Consequences

- Good: design rules are tested by name and go stale like requirements do.
- Good: the main spec stays short; detail lives next to the design that needs it.
- Bad: one more item kind, and one more place a promise can hide. `speck-check`
  flags derived requirements that look shared, so they get promoted.

## Confirmation

Tests tagged with REQ-DERIVED-001 to REQ-DERIVED-008 pass, and speck's own
designs use derived requirements once the change is built.
