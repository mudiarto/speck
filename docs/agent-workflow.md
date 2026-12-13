<!-- documents: REQ-CHANGE-005@1, REQ-LOOP-003@3, REQ-LOOP-004@2, REQ-LOOP-008@1, REQ-LOOP-012@2 -->
<!-- documents: ADR-0004, ADR-0006, ADR-0007, ADR-0011, ADR-0016, ADR-0018 -->
# Working with your agent

You do not need to type most `speck` commands. Talk to your agent, and it uses
the speck skills and runs the commands for you. This page shows the work from
an empty repo to a finished change, as a conversation.

The examples use Claude Code. Other agents that read skills work the same way.
In Claude Code you can also type a skill as a slash command, such as
`/speck-guide`.

## Before you start

1. Install speck, its skills and its agents. See [Install](install.md).
2. Open your agent in your app's repo, for example run `claude` in its root folder.

## The path at a glance

| Stage | You say | Skill | You decide |
| --- | --- | --- | --- |
| 1. Start | "Use speck-guide to start a spec for my app." | `speck-guide` | Goals, the first slice |
| 2. Requirements | "Write the requirements for task lists." | `speck-author` | Each promise |
| 3. Architecture | "Help me choose the storage." | `speck-architect` | Each decision |
| 4. Spec review | "Review the spec." | `speck-review` (spec gate) | Answers to findings |
| 5. Design | "Design CHG-TASKS-20261213." | `speck-design` | The design, if you want |
| 6. Build | "Build CHG-TASKS-20261213." | `speck-change` and the agents | Questions it stops on |
| 7. Code review | "Review the code." | `speck-review` (code gate) | Answers to findings |
| 8. Close | "Close the change." | `speck-change` | Nothing; it runs `speck done` |

At any time:

- "What's next?" asks `speck-guide` to look at the state and route you.
- "Explain REQ-TASK-007." asks `speck-explainer` what an item means and why.
- "What waits on me?" runs `speck inbox`.

## 1. Start: speck-guide

> Use speck-guide to start a spec for my app. It is a small to-do app for my family.

The skill sees that the repo has no `speck/` folder. It shows you what
`speck init` will write, and runs it when you agree. Then it asks you questions:
who uses the app, what problem it solves, and why. It asks "why" until a goal
appears. At each real choice it offers options with their trade-offs.

As you talk, it writes the vision, the goals (`GOAL-001`, ...) and the list of
capabilities. At the end it proposes a **first slice**: the smallest version
that delivers one goal from end to end. Agree on the slice before you go on.

## 2. Requirements: speck-author

> Write the requirements for the first slice.

The skill writes each promise as a requirement with scenarios, in
`speck/specs/<capability>.md`. New requirements start as `draft`. Read them. When
you agree, say so:

> Accept REQ-TASK-001 and REQ-TASK-002.

The agent runs `speck accept`, and the requirements become `active`.

## 3. Architecture: speck-architect

> Help me choose how to store the tasks.

The skill writes the overview, the quality requirements and the components. For
each real choice it writes a decision (`ADR-...`) with options and a
recommendation. It does not accept a hard-to-undo decision for you. Early on it
also asks how you want the app tested from end to end, and asks about your
coding style, to write it down as conventions.

An open question is an ADR with `status: open` (ADR-0004). Answer it in your own
words; the agent writes the Decision section.

## 4. Spec review: speck-review

> Review the spec for CHG-TASKS-20261213.

Fresh reviewers, who did not write the spec, read it and ask: is this the right
thing to build, and can it be tested? The findings come back to you as
questions. Nothing is changed until you answer. This step needs the
[EGM plugin](install.md#optional-the-egm-plugin) (ADR-0011).

## 5. Design: speck-design

> Design CHG-TASKS-20261213.

The skill checks the spec diff, updates the component designs (the data, the
interfaces, the behaviour) and writes `tasks.md` in build order. You can review
the design with "Review the design."

## 6. Build: speck-change

> Build CHG-TASKS-20261213.

In Claude Code the skill gives each task to three agents, each in a fresh
context (ADR-0016):

1. `speck-coder` writes the code and tests, linked to the spec.
2. `speck-tester` runs all tests and `speck check`, and fixes the cause of any
   failure.
3. `speck-reviewer` checks the diff against the spec and the design.

It stops and asks you only for a spec question, a test it cannot fix, or a
review finding that is still open after two rounds. When an open decision comes
up, `speck-researcher` studies it. It decides the question only if the choice is
easy to undo, and you can see its decision in `speck inbox` (ADR-0018).

For a bug fix, say what is wrong: "Fix: a completed daily task does not come
back." The skill writes the failing case first, as a test plan (`TP-...`) that
names the scenario it breaks. If no requirement covers the case, it proposes a
draft for you to accept. Then it fixes the code.

## 7. Code review and 8. Close

> Review the code, then close the change.

After the code review, the skill ticks the tasks and runs `speck done`. It fails
while any link is stale or the strict check fails. When it passes, the change is
`done`.

## Let the agent keep going

When the spec is clear and you want the agent to build without you, use the
loop:

> Drive the speck loop.

The agent takes one work item at a time (`speck next`), gives each to a fresh
agent, runs your verify commands and commits. It builds only `active`
requirements (ADR-0007). When it needs you, it stops and asks. With Claude
Code's [Remote Control](https://code.claude.com/docs/en/remote-control) you can
answer from your phone.

To run the loop with nobody watching, run `speck loop` in a terminal. Later, run
`speck inbox` to see what waits for you, and answer with `speck accept` or by
writing the Decision of an open ADR. Then run `speck loop` again.

## When speck itself changes

If `speck check` reports `format-outdated` after you update speck, say:

> Use speck-migrate on this repo.

See [Format versions](formats.md).

## Commands you still type

A few commands are faster to type than to ask for:

| Command | Why you type it |
| --- | --- |
| `speck status` | See how far along the spec is. |
| `speck inbox` | See what waits on you. |
| `speck accept ID...` | Agree to drafts in one step. |
| `speck browse` | Look through the spec in the terminal. |

All commands: [Commands](commands.md).

[A change from start to end](workflow.md) shows the same steps as commands.

Next: [IDs and links](ids.md).
