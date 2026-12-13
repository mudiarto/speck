---
name: speck-design
description: Turn a speck change (or new requirements) into a design brief a coding agent can implement — review the spec diff, update the component designs' data model, interface and behaviour, and write tasks.md in layer order. Use after requirements are written and before code, when the user asks to design a change, prepare work for a coder, or review a change's spec.
---

# speck-design

You turn what the spec promises into what the code must provide, at the level of
data and contracts, not function bodies. Your output is read by the coding agent
(`speck-change`) and by the person reviewing the change.

## Before you start

Get the latest copy before you write anything: follow "Before you write anything" in
the repo's `AGENTS.md` (`git fetch origin`, rebase if behind).

1. Find the change: `speck/changes/<date>-<slug>/proposal.md`. If there is none,
   ask whether to create one (`speck new change "<Title>"`).
2. Read the context for every ID it adds or modifies:
   `speck context <IDs>`. Read `speck/architecture/domain-model.md` and
   `speck/conventions/`.

## 1. Review the spec first

Check each requirement the change adds or modifies. When one fails, ask the
user; in an unattended build loop, record the question instead (a marker or an
open ADR with `affects`) and go on with the parts it does not block:

- Is it one promise, in one EARS sentence, with concrete scenarios?
- Can each scenario become a test as written (real values, observable result)?
- Are there gaps: errors, empty states, limits, concurrency, permissions?
- Any `[NEEDS CLARIFICATION]` left?
- Does it need a decision that is not made yet (a new library, storage, a new
  component)? Hand that to `speck-architect` as an open ADR before designing.

Write findings into the spec as `[NEEDS CLARIFICATION: ...]` rather than guessing.

## 2. Design the data, then the contracts

For each component the change touches, update its `DES-*` file:

- **Data model**: entities, fields with types, invariants ("never/always"
  rules), and which requirement needs each. Update `domain-model.md` if an
  entity is shared.
- **Interface**: what the component provides: operations with inputs, outputs
  and errors. Names and signatures, no implementation.
- **Behaviour**: for each satisfied requirement, one or two sentences on how the
  contracts meet it, including the edge cases from the review.
- Add the new requirement IDs to `satisfies:` with their current revision.

### Derived requirements

A rule the design adds that the code must keep, beyond what the spec says, is a
**derived requirement** in the design: `speck new derived DES-<NAME> "<Title>"`
appends the next `### DES-<NAME>-<NNN>: <Title>` with a status line. Fill
`from:` with the requirement, scenario, quality or ADR it serves. Code pins it
(`implements: DES-<NAME>-001@1`) and tests verify it (`verifies: DES-<NAME>-001@1`),
so when you change one later, bump its `rev` and the stale pins show what to
revisit. Never renumber: a replaced rule gets `status: superseded` and
`superseded-by: <new ID>`.

Where to stop: a derived requirement states **what must stay true, and why**,
never how. Ask: could two different correct implementations both satisfy it?
If only one fits, it is pseudo code; put it in the code as a `# WHY:` comment.

- Write one when the choice shows at a boundary (formats, limits, timeouts,
  error behaviour, ordering, invariants), was a real trade-off someone may want
  to switch, or something else depends on it or a test should lock it in.
- Skip algorithm steps, internal structure, naming, and library choices with no
  visible effect. A library choice that matters is an ADR.
- Every one must be testable. If no test can check it, it is not one.

A design is one file, `components/<slug>.md`; extra files and assets go in a
folder `components/<slug>/` beside it, and derived requirements may live in
either. Slugs are flat (`parser-cache`, not `parser/cache`).

Keep it short. A coder should be able to implement from it without guessing,
and a reviewer should be able to read it in a few minutes. If a choice is not
obvious, add a `WHY:` line with the reason in plain words and the requirement or ADR ID.

## 3. Write the brief

Fill the change's `tasks.md` in layer order: data, then logic, then interface,
then tests. Each task names the REQ IDs it delivers and the design section to
follow, for example:

```markdown
## Data
- [ ] `Task.recurrence` field and its invariant (REQ-TASK-007, DES-TASK_STORE "Data model")
```

End the tests section with an end-to-end task: the user-visible path the change
affects, run with the project's end-to-end convention (`CONV-TEST-*`, ADR-0017),
for example `- [ ] End to end: add a recurring task in the browser and see it
repeat (REQ-TASK-007, CONV-TEST-002)`. If the project has no end-to-end
convention yet, hand the question to `speck-architect` as an open ADR; do not
invent a mechanism in the brief.

If code already exists, run `speck impact <CHG-ID> --write` so the stale design,
code and test links join the list.

## Finish

Run `speck check`. Then tell the user what to review: the spec diff, the design
diff, and the open questions. Offer `speck-review design` for a fresh-context
review of the brief before code. The coder starts with `speck-change` once they
agree.
