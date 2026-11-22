# Agent guide

This repo is specified with speck. The spec in `speck/` is the source of truth;
code follows it.

## Before you write code

1. Read `speck/README.md`, `speck/product/principles.md` and `speck/conventions/`.
2. For the IDs you are working on, run `speck context <ID>...` and read the output.
3. If anything is unclear, add `[NEEDS CLARIFICATION: question]` to the spec and ask;
   do not guess.

## While you write code

- Build in layer order: data model, then logic, then interface.
- No code without a spec link. Every module carries an `implements: <IDs>` tag in
  its docstring or header comment, naming the design and requirements it delivers.
  Public functions carry one too. `speck check` warns about untraced code files.
- Explain non-obvious code with a `# WHY:` comment: the reason in plain words,
  then the spec ID, for example
  `# WHY: removed requirements keep their numbers, so never reuse one (REQ-CHANGE-004)`.
- Every test names what it proves: `# verifies: REQ-<CAP>-<NNN>.<n>@<rev>`.

## When rules disagree

The project's rules win. `speck/conventions/` and this file come before personal
instruction files such as `~/.claude/CLAUDE.md`. If a project rule looks wrong,
say so and ask; do not quietly follow the personal one instead.

## Before you finish

Run `speck check`. Errors must be fixed. Report warnings you could not fix.
