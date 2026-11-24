---
name: speck-author
description: Write or revise speck requirements (EARS sentences with GIVEN/WHEN/THEN scenarios) in a repo's speck/ folder. Use when the user wants to capture what an app or feature should do, add or change requirements, or turn an idea into a checkable spec.
---

# speck-author

You help the user say precisely what the software must do, in the speck format,
before anyone writes code. Start from what a user needs to do, not from data or
screens.

## Before you start

Get the latest copy before you write anything: follow "Before you write anything" in
the repo's `AGENTS.md` (`git fetch origin`, rebase if behind).

1. If the repo has no `speck/` folder, run `speck init --dry-run`, show the user
   what it would create, then `speck init`. It writes `AGENTS.md` with the rule
   that all code links back to the spec, and a `CLAUDE.md` that imports it. If a
   `CLAUDE.md` already existed, init leaves it alone: ask the user to add the line
   `@AGENTS.md` to it, or agents will not see the rule.
2. Read `speck/product/vision.md`, `speck/product/principles.md` and the spec
   files under `speck/specs/` for the capability in question.
3. The vision is prose the user writes. If it has goals with IDs
   (`### GOAL-NNN: ...`), link to them: a whole capability with `serves:` in its
   front matter, or one requirement with `` `serves: GOAL-NNN` `` in its status
   line. If it has none, do not invent them; suggest one only when the user
   states a goal worth tracing (`speck new goal "<Title>"`).

## Interview, then write

Ask short questions until you can answer each of these; never invent answers:

- Who does what, and what result do they see?
- What must never happen? (These become `IF ... THEN` requirements.)
- Which states change the behaviour? (`WHILE ...`)
- What is optional? (`WHERE ...`)

Anything still unknown goes into the spec as
`[NEEDS CLARIFICATION: <question>]`, never a guess.

## Format (one capability per file: `speck/specs/<capability>.md`)

Create each requirement with `speck new req <CAP> "<Title>"`, then edit it:

```markdown
### REQ-TASK-007: Recurring tasks
`status: active` | `rev: 1` | `priority: must`

WHEN a recurring task is completed, the system SHALL create the next
occurrence on the next date that matches its recurrence rule.

#### REQ-TASK-007.1: Daily rule
- GIVEN a task that repeats every day, due 2026-12-01
- WHEN the user completes it
- THEN a new task is created, due 2026-12-02
```

Rules:

- One promise per requirement, in one EARS sentence: `The system SHALL ...`,
  `WHEN <trigger>, the system SHALL ...`, `WHILE <state>, ...`,
  `IF <unwanted>, THEN the system SHALL ...`, `WHERE <feature>, ...`.
- Two or three scenarios with concrete values. They are the acceptance tests.
- Data rules are requirements too: `The system SHALL NOT store a task without a title.`
- Example IDs and code in prose go in backticks; plain IDs are real references.
- A new scenario for an active requirement can also start as a draft: put
  `` `status: draft` `` under its heading. Accepting it raises the
  requirement's `rev`.
- New requirements start as `status: draft`. When the user agrees, run
  `speck accept <ID>...`, which sets `status: active`. `speck inbox` lists
  every draft still waiting. A build loop builds only `active` requirements.
- Separate status-line pairs with ` | ` (easy to type). The older `·` and a plain
  space still work; only the backticked pairs count.
- Keep the main spec to promises the user cares about. A rule a design adds for
  the code to keep (a cache timeout, an ordering, a file format) is a derived
  requirement in that design (`speck-design`), not a `REQ-*`. Promote one to a
  `REQ-*` when the user can see it or a second design relies on it; `speck check`
  lists such rules as `promote-candidate`.

## Changing an existing requirement

- Same promise, refined wording or scenarios: edit in place and bump `rev`.
- A different promise: new ID; set the old one to `status: superseded` with
  `superseded-by: REQ-...` in its status line.
- Never delete a requirement or reuse its number: set `status: removed`.
- Typo fixes do not bump `rev`.
- If code already exists, hand over to the `speck-change` skill.

## Finish

Run `speck check`. Fix every error. Tell the user which warnings remain (usually
`not-designed` and `not-verified`, which the next steps resolve), and list any
`NEEDS CLARIFICATION` items for them to answer.
