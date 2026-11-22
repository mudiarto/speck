---
id: ADR-0007
status: accepted
date: 2026-11-22
area: product
affects: [REQ-LOOP-002, REQ-LOOP-004, REQ-LOOP-005]
---
# The loop builds only active requirements

## Context and problem

An unattended agent finds gaps and ambiguities as it works. Which spec changes may
it make on its own, and which wait for the user?

## Decision drivers

- The user decides what the software promises; the agent decides how to build it.
- A question should block only the work it touches, so the loop keeps going.
- The review surface stays the spec diff in a pull request.

## Options

- A. The agent may not touch the spec; every finding stops the loop.
- B. `status` is the line: the loop builds only `active` requirements. It may write
  `draft` requirements, scenarios for `draft` items, open ADRs and
  `NEEDS CLARIFICATION` markers, each with options and a recommendation. Changing
  an `active` requirement's promise (a `rev` bump) is a question for the user.
- C. The agent may change any requirement and the user reviews afterwards.

## Decision

Chosen: B, agreed with the user on 2026-11-22. `active` means "the user agreed".
Real alternatives go in an open ADR whose `affects` names the draft, so answering
the ADR settles both. The user accepts drafts with `speck-accept`. The policy is
named in `speck.toml` as `[loop] approve = "promises"`, and the agent's prompt
carries it.

## Consequences

- Good: the loop never builds a promise the user has not agreed to.
- Good: designs, tasks, code, tests and typo fixes need no approval, so the loop
  rarely stops.
- Bad: a draft that many tasks depend on stops all of them until the user answers.

## Confirmation

`speck-next` skips tasks that name a draft or blocked item (REQ-LOOP-005.1), and
the `speck-loop` skill states the policy.
