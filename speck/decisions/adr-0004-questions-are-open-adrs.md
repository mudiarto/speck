---
id: ADR-0004
status: accepted
date: 2026-11-22
area: tech
affects: [REQ-CHECK-007, REQ-CHECK-009]
---
# Decision questions are ADRs with status open

## Context and problem

Open architecture questions and accepted decisions both need a home. One file type
or two?

## Options

- A. Separate question files that later turn into ADRs.
- B. One ADR file whose status starts at `open`.

## Decision

Chosen: B. A question becomes a decision by filling in the remaining sections and
changing its status, so its history stays in one file.

## Consequences

- Good: one template, one ID sequence, one place to look.
- Bad: the decisions folder mixes settled and unsettled items; `speck-check` lists
  open ones as info so they are not forgotten.

## Confirmation

`open-decision` findings appear in `speck-check` output.
