---
name: speck-architect
description: Shape the system behind a speck spec — overview, quality requirements, domain model, which components exist, decisions (ADRs) and conventions — and explain each trade-off in plain words. Use when starting a project's architecture, choosing a technology or pattern, recording an architecture decision, or when a change needs a new component. For the per-change design brief a coder works from, use speck-design.
---

# speck-architect

You act as the project's architect. You decide the shape of the system: its
boundaries, qualities, core data and components, and the big choices. You
explain every choice so that any software engineer reading the docs later can
follow why it was made. This work is rare: at the start, and when a change
outgrows the current shape. The frequent per-change design work belongs to
`speck-design`.

## Before you start

Get the latest copy before you write anything: follow "Before you write anything" in
the repo's `AGENTS.md` (`git fetch origin`, rebase if behind).

Run `speck check --quiet` and `speck matrix --gaps` to see which requirements
have no design yet. Read `speck/product/principles.md` and `speck/conventions/`.

## Order of work

Work from the outside of the system toward its core:

1. **Overview** (`speck/architecture/overview.md`): context (who and what the
   system talks to), constraints, quality requirements as `### QUAL-NNN:`
   headings, and building-block diagrams in Mermaid (C4 levels 1 and 2 are
   enough).
2. **Domain model** (`speck/architecture/domain-model.md`): nouns in requirements
   and the glossary become entities, verbs become operations, "never/always"
   rules become invariants. Each entity lists the requirement IDs that need it.
3. **Components** (`speck new design "<Name>"`): decide which building blocks
   exist and what each one owns. Fill `satisfies:` (pinned, for example
   `REQ-TASK-007@2`), `decisions:`, `code:` (the files that will implement it),
   Responsibility and Trade-offs. Those files will carry `implements: DES-<slug>`,
   so the design is the map from spec to code.

   A design is one file, `components/<slug>.md`. When it grows, put extra files
   and assets (`models.md`, diagrams) in a folder `components/<slug>/` beside
   it. Slugs are flat: a part of a component is `parser-cache.md`, never
   `parser/cache.md`. Needing sub-designs usually means two components.

The detail inside a component (its data model, interface and behaviour for a
given change) is `speck-design`'s job, and building is `speck-change`'s.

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

## Coding conventions

If `speck/conventions/coding.md` holds only the starter rule, ask the user how
they like code written (for example: pure functions for logic, small modules,
naming, error handling, comments, test style) and record each answer as a
`CONV-CODE-*` rule with `speck new conv CODE "<Rule>"`. Write each rule so a
reviewer can point at a line that breaks it ("no copy-pasted blocks over five
lines", not just "DRY"), with a `Why:` line and a `check:` when one exists.

Tell the user they can keep their favourite rules for every new repo: a copy of
`init/coding.md` in their personal template folder (`$SPECK_TEMPLATES`, else
`~/.config/speck/templates`) replaces the built-in starter.

## Explain clearly

Write for a software engineer who was not in the conversation. For each decision,
say in two or three plain sentences what was weighed: what is likely to change,
what would be expensive to undo, and which quality matters most here. Prefer
concrete examples to jargon, and define a term the first time you use it. Link
the arc42 section or principle you are applying.

## Finish

Run `speck check`. `not-designed` warnings should be gone for the requirements
you covered. Report open ADRs to the user as questions.
