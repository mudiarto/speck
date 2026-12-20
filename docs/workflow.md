<!-- documents: REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-003@1, REQ-CHANGE-007@1, REQ-CHANGE-008@1 -->
<!-- documents: REQ-LOOP-004@2, REQ-LOOP-005@1, REQ-LOOP-008@1, REQ-LOOP-012@2 -->
<!-- documents: ADR-0004, ADR-0006, ADR-0007, ADR-0018 -->
<!-- documents: CONV-DOC-001 -->
# A change from start to end

All work in a speck repo goes through a **change**: a new feature, a changed
behaviour or a bug fix. This page shows the steps. You can do the steps by hand,
or ask your agent to do them with the `speck-change` skill.
[Working with your agent](agent-workflow.md) shows the same steps as a
conversation.

## The steps

| Step | You do | Command or skill |
| --- | --- | --- |
| 1. Propose | Say what you want and why. | `speck new change "Title"`, skill `speck-change` |
| 2. Write the spec | Add or change requirements and scenarios. | skill `speck-author` |
| 3. Accept | Agree to the change and its new items. | `speck accept CHG-... REQ-...` |
| 4. Design | Update the component designs; write the task list. | skill `speck-design` |
| 5. Build | Write code, tests and docs, linked to the spec. | skill `speck-change`, agents |
| 6. Review | Check the work with fresh eyes. | skill `speck-review` |
| 7. Close | Prove that nothing is stale, and close the change. | `speck done CHG-...` |

## 1. Propose

```sh
speck new change "Late completion"
```

This makes a folder such as `speck/changes/2026-12-10-late-completion/` with two
files:

- `proposal.md`: why the change is needed, what changes and what is out of scope.
  Its front matter lists the items that the change `adds`, `modifies` and `removes`.
- `tasks.md`: the to-do list, in layer order.

## 2. Write the spec

Write the new promise first, before any code. Use EARS sentences ("WHEN ... the
system SHALL ...") and GIVEN, WHEN, THEN scenarios. New items start as `draft`.

To change an existing promise, edit it and increase its `rev`. Do not reuse a
removed number.

If a real choice comes up, such as which library to use, record it as a decision
(`speck new adr "Title"`). A question that waits for an answer is a decision with
`status: open` (ADR-0004).

## 3. Accept

Drafts wait for you. See them with `speck inbox`. Accept them when you agree:

```sh
speck accept CHG-LATE_COMPLETION-20261210 REQ-TASK-008
```

## 4. Design and plan

The `speck-design` skill updates the component designs and writes `tasks.md`.
Then list every place that the change makes stale:

```sh
speck impact CHG-LATE_COMPLETION-20261210 --write
```

This adds one task per stale link to `tasks.md`, in this order: designs, data,
logic, interface, tests, then user docs.

## 5. Build

Build in layer order: the data model, then the logic, then the interface. Every
part points to the spec:

- Each module has an `implements:` tag that names its design. Each function, class or
  constant that delivers a requirement names it in its own tag. The module tag need
  not list it.
- Each test has a `# verifies:` tag for the scenario that it proves.
- Each user doc page that explains a changed item gets its pin moved, and its
  text fixed (CONV-DOC-001).

In Claude Code, the `speck-change` skill gives each task to the `speck-coder`
agent, then to `speck-tester`, then to `speck-reviewer`. It stops and asks you
only when it needs a decision.

## 6. Review

Ask for `speck-review` at any of three gates:

- **spec**: is this the right thing to build?
- **design**: does the design meet the spec?
- **code**: does the code meet the design?

The findings come back as questions for you. Nothing is changed for you.

## 7. Close

```sh
speck done CHG-LATE_COMPLETION-20261210
```

`speck done` fails while any link is stale or `speck check --strict` fails. When
both pass, it sets `status: done` in the proposal. Use `--dry-run` to see the edit
first.

## Let the agent run the loop

`speck loop` runs the steps above without you. It asks `speck next` for the next
work item, starts a fresh agent for it, runs your verify commands and commits.
It stops when everything is done, or when it needs you (ADR-0006).

```sh
speck status                # how far along the spec is
speck loop --dry-run        # show the next work item and the agent command
speck loop                  # run until done (exit 0) or blocked (exit 1)
speck inbox                 # what waits for you
speck accept REQ-TASK-008   # agree to a draft
speck loop                  # continue
```

The loop builds only `active` requirements (ADR-0007). A new idea from the agent
becomes a draft or an open decision, with a recommendation. A question blocks
only the items it names; the loop goes on with the rest.

To review before the loop builds, set `review = ["design"]` or `["code"]` in the
`[loop]` table. See [Settings](settings.md).

To run the loop with you watching, open a normal agent session and ask it to
"drive the speck loop". It asks you each question when it blocks.

Next: [Commands](commands.md).
