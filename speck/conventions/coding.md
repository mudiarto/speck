# Coding conventions

Standing rules for every change to speck's code. Each one comes from a decision.

### CONV-CODE-001: Layered imports
`status: active` · `from: ADR-0002` · `check: tests/test_layers.py`

Modules SHALL import only from their own layer or lower ones:
`model`, `config` (data) < `parse` < `rules`, `queries`, `progress`, `scaffold`,
`loop`, `fmt` (logic) <
`cli`, `commands` (interface).
Why: the data model stays stable and reusable when the interface changes.

### CONV-CODE-002: Code names its spec where it delivers it
`status: active` · `from: ADR-0001, ADR-0012` · `check: speck-check`

Every module docstring SHALL carry an `implements:` tag naming the file's component
design (`DES-<NAME>`). A function, class, constant or block of complicated logic that
directly delivers a spec item SHALL name that item in its own `implements:` tag, on
its own line. The module tag need not list those items: to see all that a file
delivers, run `rg 'implements:' <file>`. A module with nothing inside it to tag names
its requirements in the module tag. Helpers need no tag, and a block needs one only
when it delivers something different from the function around it. Never tag an item
the code does not deliver. In production code, public modules, classes, functions and
methods SHALL have a Google-style docstring: a first line, then the purpose and why,
then `Args:`, `Returns:` and `Raises:` where they apply, with any `implements:` line
last. Short pure helpers may keep a one-line docstring plus tag. Tests and helper
scripts may use shorter docstrings (CONV-CODE-005).

Any part whose reason is not obvious SHALL have a `# WHY:` comment in two or three
plain lines: what the code does, why it is needed, and the spec ID (requirement,
decision or convention) that explains it when one exists, for example
`# WHY: removed requirements keep their numbers, so never reuse one (REQ-CHANGE-004)`.
Write an ID in comment text without `@<rev>`: speck does not track it there, so a
revision would go stale unseen.
Why: the owner reviews the spec, not the code; tags make each part traceable, the
module tag leads from a file to its design, and docstrings that explain purpose keep
the code readable without the spec open.

### CONV-CODE-005: Python style
`status: active` · `from: ADR-0012` · `check: review`

These rules SHALL apply to production code (`src/`). Tests and helper scripts MAY follow
them but need not; a test still names what it proves (`# verifies:`). New and changed
production code SHALL target Python 3.11+ and use modern idioms, with type hints
on every function, f-strings for formatting, and small functions that each do one
thing. Code that takes input from users, files or the environment SHALL validate it at
that boundary and fail with a clear error; it SHALL NOT hardcode secrets. Code
comments and docs use plain ASCII (no emoji or arrows) except for foreign text. Prefer
data classes and pure functions to class hierarchies (CONV-CODE-004).
Why: one predictable style for the owner and for agents, with the safety habits the
owner asks for in every project.

### CONV-CODE-003: One Output object
`status: active` · `from: ADR-0002` · `check: tests/test_cli.py`

Commands SHALL print only through `cli.Output`: results to stdout, diagnostics to
stderr, JSON Lines with `--json`.
Why: agents parse stdout; anything else on it breaks them.

### CONV-CODE-004: Pure logic
`status: active` · `from: ADR-0002`

Functions in the data and logic layers SHALL NOT print, exit or write files.
`scaffold.apply_writes` is the single exception and lives behind `--dry-run`.
Why: pure functions are easy to test and to reuse from other commands.

### CONV-CODE-006: Every line of tag IDs carries the tag
`status: active` · `from: REQ-PARSE-004` · `check: speck-check (wrapped-tag, long-tag)`

Every line that holds IDs for an `implements:` or `verifies:` tag SHALL carry that
tag, after any comment mark. To split a long tag, repeat the tag on the next line;
never continue its IDs on a line without the tag. Where `speck.toml` sets
`tag_line_length`, split any tag line longer than that limit; a line with only one
ID may stay long.

```python
"""Parse spec files.

implements: REQ-PARSE-001@3, REQ-PARSE-003@1
implements: REQ-CHECK-012@1
"""
```

Why: speck reads only the tag's own line (REQ-PARSE-004), so an ID on a line
without the tag is silently dropped. Repeating the tag keeps lines within the
project's line length, and one `rg 'implements:.*<ID>'` still finds every tag.

### CONV-CODE-007: A format change ships a migration guide
`status: active` · `from: ADR-0020` · `check: review`

A change that makes any existing spec, code tag or `speck.toml` invalid or read
differently SHALL bump `FORMAT` in `src/speck/config.py`, the `format` in this
repo's `speck.toml`, and add `skills/speck-migrate/migrations/<from>-to-<to>.md`.
Why: an old repo then fails with one clear error, and the guide tells an agent how
to bring it up to date (ADR-0020).

### CONV-CODE-008: IDs in tags and link lists are sorted
`status: active` · `from: REQ-CHANGE-009, REQ-CHECK-016` · `check: speck-check (unsorted-ids), speck-fmt`

The IDs in every `implements:`, `verifies:` and `documents:` tag, and in every link
list (front matter, status line or field bullet), SHALL be in ID order with no repeats: by kind (GOAL, REQ, DES,
ADR, TP, CONV, QUAL, CHG), then NAME, then NUMBERS as numbers. A tag on several
lines SHALL hold one kind per line. Run `speck-fmt --write` instead of sorting by
hand.

```python
"""Parse spec files.

implements: REQ-PARSE-001@3, REQ-PARSE-003@1
implements: DES-PARSER
implements: ADR-0005
"""
```

Why: one order makes diffs small, shows repeats next to each other, and lets
`rg 'implements: REQ-PARSE'` find a module by the kind of item it serves.
