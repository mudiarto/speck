---
id: CHG-2026-11-22-product-goals-speck-explainer-and-speck-design
status: done
adds: [REQ-PARSE-008]
modifies: [REQ-TRACE-002]
removes: []
decisions: []
---
# Product goals, speck-explainer and speck-design

## Why

"Why does this requirement exist?" could only be answered by reading the vision
and guessing. And speck-architect mixed rare system-level work (overview,
qualities, ADRs) with the frequent per-change job of handing a coder a design.

## What changes

- Vision goals can carry IDs (`### GOAL-001: ...`), and a requirement or a whole
  capability file can say `serves: GOAL-001`. Optional: without it, the "why" is
  inferred from the capability's Purpose and the vision.
- `speck new goal "Title"` appends the next goal to `product/vision.md`.
- `speck context` includes the goals an item serves.
- New skill **speck-explainer**: explains any ID or file (what, why, links both
  ways, health) for a person or an agent.
- New skill **speck-design**: reviews a change's spec diff, updates the component
  designs (data model, what each service provides) and writes `tasks.md` as the
  coder's brief. speck-architect keeps system-level work and decisions.

## Out of scope

- A rule that every requirement must serve a goal.

## Risks and open questions

- None.
