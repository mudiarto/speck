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

## Goals

- Keep the specification in plain Markdown in the app's own repo, readable on GitHub.
- Give every requirement, decision and test a stable ID that `grep` can find.
- Check mechanically that requirements, designs, decisions, tests and code agree.
- Make a changed requirement produce an explicit to-do list for the agent.

## Non-goals

- Enterprise requirements management (approval workflows, roles, audit sign-off).
- A database or server. Any index is a rebuildable cache.
- Generating code. speck checks and organizes; agents and people write code.
