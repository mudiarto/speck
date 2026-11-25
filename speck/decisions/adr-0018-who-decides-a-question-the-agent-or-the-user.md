---
id: ADR-0018
status: accepted    # open | proposed | accepted | rejected | superseded
date: 2026-11-25
area: product       # tech | ui | data | product
affects: [REQ-LOOP-003, REQ-LOOP-004]
---
# Who decides a question: the agent or the user

## Context and problem

Every real choice becomes an open ADR that waits for the user (ADR-0004), and it
blocks the work it affects (REQ-LOOP-002). Many of these choices are cheap to
change later, so waiting on them slows the loop for little gain. Others shape
data, interfaces or the stack and are expensive to undo. Which questions may an
agent decide on its own?

## Decision drivers

- The loop should run until it needs the user (GOAL-005), not stop on small things.
- A wrong hard-to-undo choice costs far more than a pause.
- The user must still see every decision an agent made, and be able to overturn it.

## Options

- A. The user decides every question (today).
- B. A research agent (`speck-researcher`) studies each question: options,
  long-term effects good and bad, a recommendation, and how hard the choice is to
  undo. It decides easy-to-undo questions itself (`status: accepted`,
  `decided-by: agent`) and leaves hard-to-undo ones `open` for the user. The
  inbox lists agent decisions until the user confirms them with `speck-accept`.
- C. As B, but every agent decision stays `proposed` and blocks until confirmed.

## Decision

Chosen: B. C keeps every block, so it saves research time but not waiting time.

A question is **hard to undo** if any of these is true; when in doubt, it is hard:

- It fixes a format that is stored or sent: a file format, database schema,
  message or wire format, ID scheme.
- It fixes an interface others call: a public API, CLI command or flag, plugin
  contract.
- It picks the language, a framework, the storage engine, or a hosted service
  the code is written against.
- It touches security, privacy, personal data, licensing or money.
- Changing it later means migrating data, many call sites, or users' habits.
- It changes a promise (an `active` requirement) or a product goal.

Everything else is **easy to undo**: a library behind the project's own
interface, internal structure, defaults that a setting can change, naming inside
the code, tooling that no code depends on.

Each researched ADR records the rating and its reason in a `## Reversibility`
section, so the user can check the call.

## Consequences

- Good: the loop stops only for decisions that are expensive to get wrong.
- Good: each question arrives with research and a recommendation, decided or not.
- Bad: an agent may rate a hard choice as easy. The checklist, the "when in
  doubt, hard" rule and the inbox entry limit the damage: the user sees it and can
  overturn it while it is still cheap.
- Bad: one more agent run per question.
- Under `approve = "all-spec-changes"` the agent decides nothing: every
  researched ADR stays `open` with its recommendation.

## Confirmation

`speck-inbox` lists every `decided-by: agent` decision (REQ-LOOP-003);
`speck-accept ADR-NNNN` confirms one (REQ-LOOP-004); review checks that each
agent decision has a `## Reversibility` section.
