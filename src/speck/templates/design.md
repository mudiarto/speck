---
id: $id
status: draft
satisfies: []
decisions: []
code: []
---
# $title

## Responsibility

<What this component owns and what it never touches.>

## Data model

<Entities and fields this component owns.>

## Interface

<Public functions or endpoints, inputs, outputs, errors.>

## Behaviour

<How each satisfied requirement is met.>

## Trade-offs and limits

<What this design gives up, and why. Link the ADR.>

## Derived requirements

<!-- Rules this design adds that the code must keep: what must stay true and
why, never how. They stay the last section, so `speck new derived` appends
here. Add one with `speck new derived $id "<Title>"`. For example:

### $id.R1: Cache entries expire after 5 minutes
`status: active` | `rev: 1` | `from: REQ-XXX-001`

Code pins it with `implements: $id.R1@1`, tests with `verifies: $id.R1@1`.
-->
