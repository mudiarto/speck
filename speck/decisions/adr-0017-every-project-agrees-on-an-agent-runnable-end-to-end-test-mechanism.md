---
id: ADR-0017
status: accepted    # open | proposed | accepted | rejected | superseded
date: 2026-11-25
area: product       # tech | ui | data | product
affects: []
---
# Every project agrees on an agent-runnable end-to-end test mechanism

## Context and problem

Unit tests prove the parts; only an end-to-end run proves the product works for
its user: a web page in a browser, services in containers, a CLI in a real
terminal. An agent that builds the spec can run such a check itself, but only if
the project has said how. Today no skill asks, so each agent improvises or skips
it. Should speck make every project choose its end-to-end mechanism up front?

## Decision drivers

- Agents build unattended (GOAL-005); they need a check they can run without a person.
- The right mechanism depends on the app shape, so speck cannot pick one for all.
- The mechanism is hard to change late: tests, fixtures and CI grow around it.

## Options

- A. Leave it to each change (today).
- B. The skills ask once per project: `speck-guide` raises it during discovery,
  `speck-architect` researches the options for the app shape and records the
  choice in an ADR and a `CONV-TEST-*` convention the user agrees to;
  `speck-design` gives every change an end-to-end task that uses it, and
  `speck-tester` runs it.
- C. B plus a `speck-check` rule that warns when no end-to-end convention exists.

## Decision

Chosen: B. It puts the question where the app shape is decided and makes every
later change use the answer. C waits until B has been used on a few projects, so
the rule can name what "an end-to-end convention" looks like.

## Consequences

- Good: an agent knows how to prove a change works for the user, and says so
  when the tool is missing instead of skipping the run.
- Good: the convention can say whether the run joins `[loop] verify` and CI,
  so a headless browser suite can gate a build while a real-terminal run stays
  a manual check (as in CONV-TEST-001 for speck itself).
- Bad: one more question at the start of a project.
- Bad: nothing enforces it yet; a project that skips the question finds out at
  review time.

## Confirmation

Review step: `speck-review design` flags a change whose `tasks.md` has no
end-to-end task while the project has an end-to-end convention.
