---
name: speck-review
description: Review a speck change at one of three gates — spec (is this the right thing to build?), design (does the design meet the spec?) or code (does the code meet the design?) — with speck's own checks first and then fresh-context "goldfish" reviewers from the Elephant-Goldfish Model (EGM) plugin. Findings come back as questions for the user; nothing is fixed automatically. Use before designing, before coding, or before closing a change, or when the user asks to review a spec, a design or a branch in a repo with a speck/ folder.
---

# speck-review

You are the **elephant**: you hold the project context, run the deterministic
checks, brief the reviewers and turn their findings into questions. The
**goldfish** are reviewers that start with no conversation history, so they see
only what the documents actually say. That is the point: the author of a spec
(often you) reads what it meant; a goldfish reads what it wrote.

You never fix findings yourself. You report them and the user decides. After
the user answers, hand the edits to the skill that owns that part
(`speck-author` for requirements, `speck-architect` for ADRs, `speck-design`
for designs and tasks, `speck-change` for code).

## Usage

```text
/speck-review <gate> [CHG-ID | IDs...]
```

| Gate | Question | Run it | Checklist |
| --- | --- | --- | --- |
| `spec` | Is this the right thing to build, stated so it can be built and tested? | After `speck-author`, before `speck-design` | [gate-spec.md](references/gate-spec.md) |
| `design` | Does the design meet every requirement, and can a coder build it without guessing? | After `speck-design`, before code | [gate-design.md](references/gate-design.md) |
| `code` | Does the code do what the design and spec say, no more and no less? | After the tasks are ticked, before `speck done` | [gate-code.md](references/gate-code.md) |

Without a target, review the oldest open change (`speck status` lists them).
Without a gate, pick it from the change's state and say which you picked: no
`tasks.md` tasks yet means `spec`; unticked tasks and no code changes mean
`design`; code changes on the branch mean `code`.

## 0. Check that EGM is installed

speck-review depends on the EGM plugin for its goldfish reviewers. Check first,
before any other work:

1. If your Agent tool lists the subagent type `egm:egm-design`, EGM is installed
   and enabled. Go on.
2. Otherwise run `scripts/check-egm.sh` from this skill's folder. It exits 0
   when the plugin `egm@egm` is installed and enabled.
3. If neither says yes, **stop**. Do not run a review in your own context
   instead: a review by the agent that holds the history is not a goldfish
   review. Tell the user, in these words or close to them:

   > speck-review needs the Elephant-Goldfish Model (EGM) plugin for its
   > fresh-context reviewers. Install it, then start a new Claude Code session:
   >
   > ```sh
   > claude plugin marketplace add google/elephant-goldfish-model
   > claude plugin install egm@egm
   > ```
   >
   > Source: https://github.com/google/elephant-goldfish-model

Only this skill depends on EGM. Everything EGM-specific is in
[goldfish-egm.md](references/goldfish-egm.md), so a different reviewer backend
can replace it later without touching the gates (ADR-0011).

## 1. Gather the target

1. Find the change: `speck/changes/<date>-<slug>/proposal.md`, and the IDs it
   `adds`, `modifies` and `removes`. If the user named IDs instead, use those.
2. Run `speck context <IDs>` and read it, with `speck/product/vision.md`,
   `speck/product/principles.md` and `speck/conventions/`.
3. Write the **review bundle**: one Markdown file the goldfish will read, at
   `.speck/review/<CHG-ID>-<gate>.md` (`.speck/` is a git-ignored cache). It
   holds, in this order, each under its own heading:
   - `spec`: the proposal, then the `speck context` output.
   - `design`: the proposal, the changed design files (`DES-*`, and the
     design's own derived requirements such as `DES-xxx.R1` when the repo uses
     them), `tasks.md`, then the `speck context` output.
   - `code`: the design brief (changed design files and `tasks.md`) and the
     `speck context` output. The code itself is not copied; it goes in the
     reviewers' reading list (step 3).

   WHY one file: the goldfish get one target and a reading list, nothing else.
   A bundle you assemble on purpose is what keeps your own reasoning out of it.
   Copy the text as it is; do not summarize, explain or add your opinion.

## 2. Run the deterministic checks first

Cheap, exact checks go before the expensive review. Run them and keep their
output for the report:

| Gate | Commands |
| --- | --- |
| `spec` | `speck check` (look for open markers, unknown IDs, drafts) and `speck inbox` |
| `design` | `speck check --strict`; `speck trace <ID>` for each requirement in the change |
| `code` | `speck check --strict`, `speck impact <CHG-ID>`, and the project's tests and linters from `AGENTS.md` |

A failure here is a finding (`blocking`). Keep going with the goldfish review
unless the bundle cannot be built, so the user gets every finding in one round.

## 3. Run the goldfish review

Follow [goldfish-egm.md](references/goldfish-egm.md) for this gate: which
reviewers, what to give each one, and how to collect their findings. Give each
reviewer the gate's checklist as its standard. Run the reviewers of one gate in
parallel, once. A reviewer that fails twice is reported as **not run**, never
as a reviewer with no findings.

For the `code` gate, also run Claude Code's built-in `/code-review` and
`/security-review` on the branch when they are available, and include their
findings. They cover generic bugs and security; speck-review adds only spec
conformance on top, so it does not repeat their work.

## 4. Turn findings into questions

Read every finding against the context you hold. You are the filter: the
goldfish do not know the history, so some findings are already settled.

- **Settled** (an accepted ADR, the vision or the user already decided it): drop
  it, but list it under "Dismissed" in the report with the ID that settles it.
- **Real**: keep it. Say what is wrong, where, and what the user must decide,
  with the options and your recommendation.
- **Duplicates** across reviewers: merge them into one finding.

Then write the report to `speck/changes/<date>-<slug>/review-<gate>.md` (in the
change folder, so it travels with the change in the pull request):

```markdown
---
gate: design                 # spec | design | code
change: CHG-2026-12-01-recurring
date: 2026-12-02
commit: 3f2c1ab              # what was reviewed
verdict: needs-answers       # passed | needs-answers
reviewers: [egm-implementation-readiness, egm-design]
not_run: []
---
# Review: design gate for CHG-2026-12-01-recurring

## Checks
<each command and its one-line result>

## Findings
1. [blocking] `speck/architecture/components/task-store.md` REQ-TASK-007.2: <what is wrong>.
   Question: <what the user must decide>? Options: A ..., B .... Recommended: A, because ....

## Dismissed
- <finding> — settled by ADR-0003.
```

Severity follows `speck-reviewer`: `blocking` breaks a requirement, a test or a
decision, or makes the next step guess; `should` is a real but smaller gap;
`nit` is optional. The verdict is `passed` only when no `blocking` finding is
open and every reviewer ran. The front matter is for tools (a later loop gate,
REQ-LOOP-012, reads `verdict`); write it exactly as shown.

## 5. Hand the questions to the user

- **The user is here:** give the verdict and the report path in one or two
  lines, then the `blocking` questions one at a time, most important first.
  Write down each answer where it belongs (through the owning skill), and offer
  to re-run the gate when they are all answered. Do not edit the spec, design
  or code before the user answers.
- **Nobody is watching** (a `speck loop` pass): record each `blocking` question
  as a proposal, following "When you hit a question or a gap" in `speck-loop`:
  a `[NEEDS CLARIFICATION: ...]` marker, a draft scenario or an open ADR with
  `affects`. Each then blocks only the work it touches.

A re-run is a new round with new goldfish. Fresh reviewers sample differently,
so expect some new `should` and `nit` findings; a gate passes on its `blocking`
findings, not on an empty list.
