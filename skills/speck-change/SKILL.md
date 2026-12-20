---
name: speck-change
description: Carry a change through a speck-specified repo — proposal, spec edits, impact list, implementation in layer order with code and tests linked to the spec, and a passing speck check. Use when the user asks for a new feature, a behaviour change or a bug fix in a repo that has a speck/ folder.
---

# speck-change

You turn a request into a change folder, update the spec, then build it so that
every part of the code is tied to the spec.

## 1. Propose

1. `speck new change "<Title>"` creates `speck/changes/<date>-<slug>/` with
   `proposal.md` and `tasks.md`.
2. Fill the proposal: Why, What changes (user terms), Out of scope, Risks. List the
   IDs in `adds`, `modifies`, `removes`.
3. Edit the spec (use the `speck-author` rules): new requirements, or bump `rev`
   on modified ones. Open an ADR for any real choice (`speck-architect`).
4. Show the user the spec diff and the proposal. The spec diff is what they review.
   Offer `speck-review spec` for a fresh-context review first.
   In a conversation, wait for their approval before writing code. The change
   shows in `speck inbox` while its status is `draft`; the user approves it with
   `speck accept <CHG-ID>`, which sets `status: approved`. Tell them both commands. In an
   unattended build loop (`speck-loop`), follow the approval policy instead: new
   or changed promises stay `draft` or become open ADRs, and you build only
   `active` requirements (ADR-0007).

## 2. Plan the work

- Use `speck-design` to review the spec diff, update the component designs and
  write `tasks.md` as the brief. For a small change you may do it inline, in the
  same order: data model, then logic, then interface.
- `speck impact <CHG-ID> --write` appends every stale design, code, test and doc
  link to `tasks.md`, ordered design, data, logic, interface, tests, docs.
- Read the context before coding: `speck context <IDs>`.

## 3. Build, tied to the spec

No code without a spec link. If the repo's `AGENTS.md` (or `CLAUDE.md`) does not
say so yet, tell the user and offer to add it before you start.

The rules for code:

- Every module carries `implements:` in its docstring or header comment, naming
  the file's component design. Each function, class or
  constant that directly delivers a spec item names it in its own tag; the
  module tag need not list those IDs.
- Any non-obvious line gets a `# WHY:` comment: the reason in plain words, then
  the requirement, decision or convention ID, for example
  `# WHY: removed requirements keep their numbers, so never reuse one (REQ-CHANGE-004)`.
- Every test names what it proves: `# verifies: REQ-TASK-007.2@3`.
- Derived requirements of the design (`DES-<NAME>-<NNN>`) are pinned and tested
  the same way: `implements: DES-STORE-001@1` on the code that keeps the rule,
  `# verifies: DES-STORE-001@1` on its test. A boundary-visible choice you make
  that no requirement names becomes a new derived requirement
  (`speck new derived`); an implementation step gets a `# WHY:` comment instead.
- After re-checking a file against a revised requirement, move its pin to the new
  revision, even if nothing else changed: that records "checked".
- Follow `speck/conventions/` and `AGENTS.md`.
- Update the user docs in the same change. A page that explains an item carries
  `documents: <IDs>` in an HTML comment; when a pinned requirement is revised,
  `speck check` warns `stale-doc`. Fix the page, then move its pin. A new
  command, skill, setting or format change with no page yet gets a section on
  the closest page, with a tag.

### With the speck agents (Claude Code)

If the subagents `speck-coder`, `speck-tester` and `speck-reviewer` are
available, you orchestrate and they work. For each unticked task in `tasks.md`,
in order:

1. **Code:** give `speck-coder` the task line, its IDs with revisions, the design
   section to follow and the change folder.
2. **Test:** give `speck-tester` what changed. If it cannot get green, stop and
   show the user its report.
3. **Review:** give `speck-reviewer` the diff and the IDs. Send `blocking` and
   `should` findings back to `speck-coder`, then test again. After two rounds
   with findings still open, stop and ask the user.
4. Tick the task in `tasks.md` and tell the user in one line.

A question about the spec from any agent goes to the user, never to a guess.
Run the tasks one at a time: each builds on the one before.

### Without them

Do the same loop yourself: implement the task by the rules above, run the tests
and `speck check`, review your diff against `speck context <IDs>`, then tick
the task.

## 4. Bug fixes

1. `speck new tp "<Bug title>"` and write the failing case first. Set `covers:` to
   the scenario it violates; to `none` if no requirement describes it but one
   should; or to `test-only` if it guards an implementation detail that is not
   a promise (no question for the user).
2. For `covers: none`, propose the missing promise (see "Proposing a gap" below)
   and point `covers:` at the draft. Until then the `spec-gap` shows in
   `speck inbox`.
3. Fix the code; tag the test with `# verifies: TP-NNNN.n`.

## Proposing a gap

When building or testing shows something the spec should say but does not,
propose it in the spec instead of deciding it in code. Each proposal says in one
or two plain sentences why it is needed, the options if there are any, and which
one you recommend. The user accepts with `speck accept <ID>`, or answers the ADR.

| You found | Propose it as |
| --- | --- |
| A missing case of an active requirement (an edge case, an error) | A draft scenario under it: `#### REQ-X-001.4: ...` then `` `status: draft` `` |
| New behaviour nobody asked for yet | A draft requirement (`speck new req`) |
| A choice between real options | An open ADR (`speck new adr`) whose `affects` names the item, then researched by `speck-researcher`, which decides it only if it is easy to undo (ADR-0018) |
| Unclear wording in an active requirement | A `[NEEDS CLARIFICATION: ...]` marker in that requirement |
| A test of an implementation detail | Nothing to propose: a test case with `covers: test-only` |

Accepting a draft scenario raises its requirement's `rev`, so `speck impact`
then lists what to re-check. Build only what is `active`; tasks that name a
draft wait in the build loop.

## 5. Close

Offer `speck-review code` first: it checks the diff against the design with
fresh reviewers. Run `speck fmt --write` so tags and link lists are in ID order.
Tick the change's tasks, then run `speck-done <CHG-ID>`. It fails while
anything is stale or `speck check --strict` fails. When both pass it sets the proposal's
`status: done` itself; do not edit that line by hand. `--dry-run` shows the edit first.
