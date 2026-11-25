---
id: ADR-0016
status: accepted    # open | proposed | accepted | rejected | superseded
date: 2026-11-25
area: tech          # tech | ui | data | product
affects: []
---
# Model tier per speck subagent

## Context and problem

The subagents in `agents/` inherit the model of the session that starts them.
Coding a task from a written brief and fixing failing tests need less judgment
than reviewing a diff against the spec, so running all of them on the top model
costs more than it gives. Which model should each subagent run on?

## Decision drivers

- Cost and speed of the many coder and tester runs.
- Review quality: a missed finding costs more than the review itself.
- The tier should stay current without editing the files for each new model.

## Options

- A. Inherit the session model (today).
- B. A fixed tier per agent in its frontmatter: `sonnet` for the agents that
  follow a brief (`speck-coder`, `speck-tester`), `opus` for the agents that
  judge (`speck-reviewer`, and any later research agent).
- C. Exact model IDs per agent.

## Decision

Chosen: B. The brief from `speck-design` carries the judgment, so the coder and
tester only follow it; the reviewer is the last check before a change closes and
gets the strongest model. Tier aliases follow new releases without edits, which C
does not.

## Consequences

- Good: cheaper and faster coding and test runs; reviews keep the top model.
- Good: a user can still override a tier by editing the agent file.
- Bad: the frontmatter `model` key is Claude Code only; other agents ignore it.
- Bad: the unattended `speck-loop` starts its own agent process, so the subagent
  tiers do not apply to it; its model is set in `[loop] agent`, for example
  `["claude", "-p", "--model", "opus"]`.

## Confirmation

Review step: each file in `agents/` has a `model:` line that matches this ADR.
