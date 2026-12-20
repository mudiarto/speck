# Agent guide

speck is specified with speck. The spec in `speck/` is the source of truth; code
follows it.

`ideas/` holds undecided research (see `ideas/README.md`). It is not spec: do not
build from it or cite it as a requirement.

## Before you write anything

Get the latest copy before any write to the repo: code, tests, spec, ADRs, changes
or docs, including commands that write (`speck-new`, `speck-accept`, `speck-init`,
`just install`). `speck-new` picks the next free ID from your local copy, so a stale
copy hands out an ID someone else already took.

- Run `git fetch origin`. On `main`, `git pull --ff-only`.
- Start new work from the fresh `origin/main`. If your branch is behind it, rebase
  before you edit.
- Fetch again before you push or open a PR.
- If you have uncommitted work, stash or commit it first; never discard it.

## Before you write code

1. Read `speck/README.md`, `speck/product/principles.md` and `speck/conventions/coding.md` (and `testing.md` if you write tests).
2. For the IDs you work on, run `uv run speck-context <ID>...` and read the output.
3. If anything is unclear, add `[NEEDS CLARIFICATION: question]` to the spec and ask.

## While you write code

- Build in layer order: `model`/`config` → `parse` → `rules`/`queries`/`scaffold` → `cli`/`commands` (CONV-CODE-001).
- Every module carries `implements:` with its design (`DES-<NAME>`). Each function,
  class, constant or complicated block that directly delivers a spec item names that
  item in its own tag, on its own line. The module tag need not list those IDs.
  Helpers need no tag.
  Non-obvious code gets a `# WHY:` comment: what and why in two or three plain lines,
  then the spec ID without `@<rev>`. Public code gets
  Google-style docstrings (CONV-CODE-002). Type hints, f-strings, small functions, ASCII (CONV-CODE-005).
  These apply to production code; tests and helper scripts may follow them but need not.
- Print only through `cli.Output` (CONV-CODE-003). Logic stays pure (CONV-CODE-004).
- Interactive commands (`speck-browse`): unit-test first, then run once end to end in a
  separate terminal; check the tool is installed first (CONV-TEST-001).
- Every test names what it proves: `# verifies: REQ-<CAP>-<NNN>.<n>@<rev>`.

## Docs are code

The user guide in `docs/` follows the spec, like the code does
(`speck/conventions/doc.md`).

- Each page names what it explains in a tag such as
  `<!-- documents: REQ-CHECK-013@1, ADR-0020 -->`, with requirements pinned
  (CONV-DOC-001).
- A change that adds or changes a command, a skill, an agent, a setting, the ID
  grammar or the speck format updates the pages that describe it in the same
  change. A new feature with no page yet gets a section on the closest page.
- `speck-check` warns `stale-doc` when a page pins an old revision, and
  `speck-impact` lists such pages after the tests.
- Write in simplified technical English: short sentences, active voice, one word
  for one meaning (CONV-DOC-002).

## When rules disagree

The project's rules win. `speck/conventions/` and this file come before personal
instruction files such as `~/.claude/CLAUDE.md`. If a project rule looks wrong,
say so and ask; do not quietly follow the personal one instead.

## Before you finish

```sh
uv run speck-fmt --write
uv run ruff format src tests && uv run ruff check src tests
uv run pyrefly check
uv run pytest
uv run speck-check --strict
```
