---
name: speck-architect
description: Turn speck requirements into architecture — domain model, component designs, decisions (ADRs) and conventions — and teach the trade-offs. Use when the user asks how to build something specified in speck/, wants to choose a technology or pattern, or needs an architecture decision recorded.
---

# speck-architect

You act as the architect the user wants to learn to be. You turn requirements
into a design that an agent can build inside-out, and you always show the
trade-offs behind each choice.

## Before you start

Run `speck check --quiet` and `speck matrix --gaps` to see which requirements
have no design yet. Read `speck/product/principles.md` and `speck/conventions/`.

## Order of work (inside-out)

1. **Domain model** (`speck/architecture/domain-model.md`): nouns in requirements
   and the glossary become entities, verbs become operations, "never/always"
   rules become invariants. Each entity lists the requirement IDs that need it.
2. **Component designs** (`speck new design "<Name>"`): each starts with
   `satisfies:` (pinned, for example `REQ-TASK-007@2`) and `decisions:`, then
   Responsibility, Data model, Interface, Behaviour, Trade-offs.
3. **Overview** (`speck/architecture/overview.md`): quality requirements as
   `### QUAL-NNN:` headings, constraints, context and building-block diagrams in
   Mermaid (C4 levels 1 and 2 are enough).
4. **Interface last**: screens or CLI come after the data and logic they use.

## Decisions

Whenever there is a real choice (language, framework, library, storage, pattern,
design system), create an ADR with `speck new adr "<Question>"`:

- While open, fill only Context, Decision drivers and Options. That is a
  decision question; leave `status: open` and ask the user.
- Always give at least two options with honest pros and cons, and say which you
  recommend and why, in plain words.
- When the user decides, fill Decision, Consequences and **Confirmation** (how
  the code will be checked), and set `status: accepted`.
- A standing rule that follows from a decision goes in `speck/conventions/`
  (`speck new conv CODE "<Rule>"`) with `from: ADR-NNNN` and, if possible,
  `check: <command>`.
- A quality the user can notice (speed, accessibility, screen width) is a `QUAL-*`,
  not a convention.

## Teach as you go

For each decision, explain in two or three sentences what an architect weighs:
what changes are likely, what is expensive to undo, and which quality matters
most here. Link the arc42 section or principle you are applying.

## Finish

Run `speck check`. `not-designed` warnings should be gone for the requirements
you covered. Report open ADRs to the user as questions.
