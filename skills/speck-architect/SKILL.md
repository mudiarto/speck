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
   Responsibility and Trade-offs. Those files will carry `implements: DES-<NAME>`,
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
  decision question.
- Hand it to the `speck-researcher` subagent (or follow its steps in
  `agents/speck-researcher.md` yourself). It researches the options and their
  long-term effects, and rates how hard the choice is to undo (ADR-0018): it
  decides an easy one itself (`decided-by: agent`) and leaves a hard one `open`
  with its recommendation. Ask the user only about the ones left open.
- Always give at least two options with honest pros and cons, and say which you
  recommend and why, in plain words.
- When the user decides, fill Decision, Consequences and **Confirmation** (how
  the code will be checked), and set `status: accepted`.
- A standing rule that follows from a decision goes in `speck/conventions/`
  (`speck new conv CODE "<Rule>"`) with `from: ADR-NNNN` and, if possible,
  `check: <command>`.
- A quality the user can notice (speed, accessibility, screen width) is a `QUAL-*`,
  not a convention.

## End-to-end test mechanism

Every project needs one way an agent can prove, unattended, that the product
works for its user (ADR-0017). Settle it with the first components, because
tests, fixtures and CI grow around it and it is expensive to change later.

1. If `speck/conventions/testing.md` has no end-to-end rule, open or pick up the
   ADR "End-to-end test mechanism".
2. Research the options that fit the app shape, with current docs, and give each
   one's setup cost, speed, flakiness, whether it runs headless in CI, and what
   it cannot see. Typical shapes:
   - Web UI: a browser driver such as Playwright, headless in CI.
   - Services or a stack with a database: Docker Compose, then tests against
     the running containers.
   - CLI or TUI: a terminal multiplexer the agent can type into and read
     (`zmx`, `tmux`), as in this repo's CONV-TEST-001.
   - API: an HTTP client against a started server.
   - Mobile or desktop: a simulator or emulator driver.
3. Recommend one and ask the user to agree. Do not accept this ADR without them.
4. Record it as a `CONV-TEST-*` convention (`speck new conv TEST "<Rule>"`,
   `from: ADR-NNNN`) that says: the tool and how to install it, the exact
   commands an agent runs, how to check the tool is there first (and to say so
   when it is missing, never skip silently), and whether the run is part of
   `[loop] verify` and CI or a manual check.

## Coding conventions

If `speck/conventions/coding.md` holds only the starter rules, ask the user how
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
