---
id: ADR-0003
status: accepted
date: 2026-11-22
area: tech
affects: [REQ-CHECK-008, REQ-CHANGE-001]
---
# Track change with revision pins

## Context and problem

When a requirement changes after code exists, how does anyone know which designs,
tests and code must be revisited?

## Decision drivers

- Visible in plain text and in diffs.
- No hidden state that has to be committed separately.

## Options

- A. Compare git modification dates (design older than requirement = suspect).
- B. Doorstop-style content fingerprints stored beside each item.
- C. An integer `rev` on each requirement, and `@rev` pins on every link.

## Decision

Chosen: C. Bumping `rev` is a deliberate human act that says "the promise
changed"; every older pin then becomes a stale-pin error and an impact entry.
Moving a pin records "checked against the new revision".

## Consequences

- Good: exact and readable; works without git history.
- Bad: one more thing to update; typo fixes must not bump `rev`.

## Confirmation

REQ-CHECK-008 scenarios are covered by tests tagged with their IDs.
