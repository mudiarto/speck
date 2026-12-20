# Agent guide

This repo is specified with speck. The spec in `speck/` is the source of truth;
code follows it.

## Before you write anything

Get the latest copy before any write to the repo: code, tests, spec, ADRs, changes
or docs, including commands that write (`speck new`, `speck accept`). `speck new`
picks the next free ID from your local copy, so a stale copy hands out an ID someone
else already took.

- Run `git fetch origin`. On the main branch, `git pull --ff-only`.
- Start new work from the fresh `origin/main`. If your branch is behind it, rebase
  before you edit.
- Fetch again before you push or open a PR.
- If you have uncommitted work, stash or commit it first; never discard it.

## Before you write code

1. Read `speck/README.md`, `speck/product/principles.md` and `speck/conventions/`.
2. For the IDs you are working on, run `speck context <ID>...` and read the output.
3. If anything is unclear, add `[NEEDS CLARIFICATION: question]` to the spec and ask;
   do not guess.

## While you write code

- Build in layer order: data model, then logic, then interface.
- No code without a spec link. Every module carries an `implements:` tag in its
  docstring or header comment, naming the file's component design.
  `speck check` warns about untraced code files.
- Every public function and class, and every block of complicated logic, says what
  it does and why in plain words. Where it directly delivers a spec item, it also
  carries its own `implements: <IDs>` tag on a separate line; helpers need none.
  The module tag need not list those IDs (CONV-CODE-001).
- A comment may name a spec ID to explain a reason, without `@<rev>`: speck does
  not track IDs in comment text.
- Every test names what it proves: `# verifies: REQ-<CAP>-<NNN>.<n>@<rev>`.
- User docs (`docs/` by default) are kept like code. A page names what it explains
  in an HTML comment tag `documents: <IDs>`, with requirements pinned. When you
  change a promise, a command or a setting, update the pages that describe it in
  the same change; `speck check` warns `stale-doc` for a page left behind.

## When rules disagree

The project's rules win. `speck/conventions/` and this file come before personal
instruction files such as `~/.claude/CLAUDE.md`. If a project rule looks wrong,
say so and ask; do not quietly follow the personal one instead.

## When speck-check reports format-outdated

The repo is written in an older speck format. Use the `speck-migrate` skill to
bring it up to date before any other work; the other checks do not run until then.

## Before you finish

Run `speck fmt --write` to put IDs in tags and link lists in order, then
`speck check`. Errors must be fixed. Report warnings you could not fix.
