---
status: active
---
# Vision

## Problem

When AI agents write the code, the developer's real interface to the software is
the specification: requirements, designs and decisions. Plain Markdown docs drift
from the code silently, and nothing tells you which tests or files a changed
requirement affects.

## Users

- A solo developer building small, long-lived personal apps, who reviews docs
  instead of reading every line of code.
- The coding agents working for that developer, which need small, precise context.

## Non-goals

- Enterprise requirements management (approval workflows, roles, audit sign-off).
- A database or server. Any index is a rebuildable cache.
- Generating code. speck checks, organizes and runs the agent; agents and people
  write code.

## Goals

### GOAL-001: The spec is plain Markdown in the app's repo
`status: active`

Readable on GitHub, reviewable in a pull request, with stable IDs that `grep` can find.

### GOAL-002: Docs and code are proven to agree
`status: active`

A machine checks that requirements, designs, decisions, tests and code agree.

### GOAL-003: Any item can be understood in context
`status: active`

A person or an agent can ask about one ID and get its text, its reasons and
everything linked to it, without reading the whole spec.

### GOAL-004: A changed requirement becomes a to-do list
`status: active`

Changing a promise produces an explicit, ordered list of what to revisit.

### GOAL-005: An agent builds the spec until it needs a decision
`status: active`

A coding agent can work through the spec unattended, and stops only for the
questions the developer must answer. Each question blocks only the work it touches.

### GOAL-006: The developer can navigate the spec and act on it from the terminal
`status: active`

The developer can move back and forth between vision, goals, requirements,
designs, decisions, tests and code, so the context around any item is one key
away and never has to be held in the head. From any item they can act on it
(view in detail, edit, mark done) by running the same speck command they would
type by hand. The viewer holds no logic of its own.
