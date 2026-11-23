---
id: ADR-0011
status: accepted
date: 2026-11-23
area: tech
affects: [REQ-LOOP-012]
---
# Fresh-context reviews use the EGM plugin

## Context and problem

An agent that wrote a spec, a design or code reads what it meant, not what it
wrote, so it misses its own gaps. A reviewer that starts with no conversation
history (a "goldfish") reads only the text. The `speck-review` skill needs such
reviewers at three gates: spec, design and code. Who provides them?

## Decision drivers

- The reviewers must not see the author's conversation or instruction files.
- speck stays small (principle 6): no review engine of its own to maintain.
- The choice must be easy to replace when something better appears.
- Other speck skills must keep working without it.

## Options

- A. Write speck's own reviewer subagents in `agents/` (like `speck-reviewer`).
- B. Use the reviewer subagents of Google's Elephant-Goldfish Model (EGM) plugin
  ([repository](https://github.com/google/elephant-goldfish-model)), with
  speck's gate checklists as their document standards.
- C. Make EGM optional: use it when present, else review in the same context.

## Decision

Chosen: B, agreed with the user on 2026-11-23. EGM is a hard dependency of the
`speck-review` skill only. Its reviewers run with `omitClaudeMd: true` and
read-only tools, which is the isolation speck wants, and they are maintained by
others. C was rejected because a same-context review is not a fresh review and
would give false confidence. The coupling lives in one file,
`skills/speck-review/references/goldfish-egm.md`, plus the install check.

## Consequences

- Good: real fresh-context reviews with no reviewer code in speck.
- Good: the gate checklists are speck's own, so swapping the backend keeps them.
- Bad: users must install a second plugin before `speck-review` works.
- Bad: EGM's subagent names and inputs may change between versions; the
  adapter file names the version it was written for (v0.1.1).

## Confirmation

`speck-review` stops at step 0 with the install commands when EGM is missing,
`just install` prints a note when it is missing, and no other skill names EGM.
