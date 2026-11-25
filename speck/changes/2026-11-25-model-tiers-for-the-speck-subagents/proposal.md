---
id: CHG-2026-11-25-model-tiers-for-the-speck-subagents
status: done      # draft | approved | in-progress | done | dropped
adds: []
modifies: []
removes: []
decisions: [ADR-0016]
---
# Model tiers for the speck subagents

## Why

Every speck subagent runs on the session's model. Coding from a brief and fixing
tests do not need the top model; reviewing does.

## What changes

- `speck-coder` and `speck-tester` run on `sonnet`; `speck-reviewer` runs on
  `opus` (ADR-0016).

## Out of scope

- The unattended `speck-loop` model: it is already set through `[loop] agent`.
- A research agent: it comes with its own change and follows ADR-0016.

## Risks and open questions

- A sonnet coder may need more review rounds; speck-change already stops after two.
