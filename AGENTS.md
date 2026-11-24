# Agent guide

speck is specified with speck. The spec in `speck/` is the source of truth; code
follows it.

## Before you write code

1. Read `speck/README.md`, `speck/product/principles.md` and `speck/conventions/coding.md`.
2. For the IDs you work on, run `uv run speck-context <ID>...` and read the output.
3. If anything is unclear, add `[NEEDS CLARIFICATION: question]` to the spec and ask.

## While you write code

- Build in layer order: `model`/`config` → `parse` → `rules`/`queries`/`scaffold` → `cli`/`commands` (CONV-CODE-001).
- Every module carries `implements: <IDs>`; public functions too; non-obvious code
  gets a `# WHY:` comment: what and why in two or three plain lines, then the spec ID. Public code gets
  Google-style docstrings (CONV-CODE-002). Type hints, f-strings, small functions, ASCII (CONV-CODE-005).
  These apply to production code; tests and helper scripts may follow them but need not.
- Print only through `cli.Output` (CONV-CODE-003). Logic stays pure (CONV-CODE-004).
- Every test names what it proves: `# verifies: REQ-<CAP>-<NNN>.<n>@<rev>`.

## When rules disagree

The project's rules win. `speck/conventions/` and this file come before personal
instruction files such as `~/.claude/CLAUDE.md`. If a project rule looks wrong,
say so and ask; do not quietly follow the personal one instead.

## Before you finish

```sh
uv run ruff format src tests && uv run ruff check src tests
uv run pyrefly check
uv run pytest
uv run speck-check --strict
```
