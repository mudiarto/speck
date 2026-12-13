<!-- documents: GOAL-001, GOAL-002, GOAL-003, GOAL-004, GOAL-005, GOAL-006 -->
# Why speck

## The problem

AI agents now write much of the code. You cannot read every line they write. So
your real control over the software is the description of what it must do: the
requirements, the design and the decisions.

Usually that description is a set of loose documents, or only a chat history.
This causes three problems:

1. **The docs and the code drift apart.** Nobody notices when they stop agreeing.
2. **A change has no clear scope.** When a requirement changes, nothing tells you
   which designs, files and tests must change too.
3. **The agent forgets why.** A new session sees the code, but not the reason
   for it. It can undo a decision that it does not know about.

## What speck does

speck keeps the spec as plain Markdown files in your repo, next to the code.
Every item in the spec has a stable ID. Designs, code, tests and user docs point
to the items they serve, with the ID and its revision. A command, `speck check`,
proves that all of these agree.

| Problem | What speck gives you |
| --- | --- |
| Docs and code drift | `speck check` fails when a link points to nothing, to a removed item or to an old revision. |
| A change has no clear scope | Increase a requirement's revision. Every older pin becomes an item on the change's to-do list (`speck impact`). |
| The agent forgets why | `speck context ID` gives an agent the exact spec text, goals and decisions for its task. |

## The goals

speck has six goals. Each goal has an ID in `speck/product/vision.md`.

- **GOAL-001**: The spec is plain Markdown in the app's repo. You can read it on
  GitHub, review it in a pull request and find any ID with `grep`.
- **GOAL-002**: Docs and code are proven to agree. A machine checks the links
  between requirements, designs, decisions, tests and code.
- **GOAL-003**: Any item can be understood in context. One command shows what an
  item promises, why it exists and what depends on it.
- **GOAL-004**: A changed requirement becomes a to-do list.
- **GOAL-005**: An agent builds the spec until it needs a decision. Then it asks
  you and waits.
- **GOAL-006**: You can navigate the spec and act on it from the terminal.

## What speck does not do

- speck does not write code. Agents and people write code. speck checks the
  work, organizes it and runs the agent.
- speck has no server and no database. Any file that speck writes, other than the
  spec, is a cache that you can delete.
- speck is not a tool for large teams with approval workflows and roles. It is
  made for one developer, or a small team, and their agents.

## How the parts fit

```text
  you  ---- review ---->  speck/  (requirements, designs, decisions)
                            ^
                            |  IDs and pins
                            |
  agent ---- writes --->  code, tests, docs
                            |
                            v
                       speck check  (do they agree?)
```

Next: [Install](install.md).
