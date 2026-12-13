# Coding conventions

Standing rules for every change to speck's code. Each one comes from a decision.

### CONV-CODE-001: Layered imports
`status: active` · `from: ADR-0002` · `check: tests/test_layers.py`

Modules SHALL import only from their own layer or lower ones:
`model`, `config` (data) < `parse` < `rules`, `queries`, `progress`, `scaffold`,
`loop` (logic) <
`cli`, `commands` (interface).
Why: the data model stays stable and reusable when the interface changes.

### CONV-CODE-002: Every module names its spec
`status: active` · `from: ADR-0001, ADR-0012` · `check: speck-check`

Every module docstring SHALL carry an `implements:` tag naming the design and
requirements it delivers, and every public function SHOULD carry one too. In
production code, public modules, classes, functions and methods SHALL have a
Google-style docstring: a first line, then the purpose and why, then `Args:`,
`Returns:` and `Raises:` where they apply, with the `implements:` line last. Short
pure helpers may keep a one-line docstring plus tag. Tests and helper scripts may
use shorter docstrings (CONV-CODE-005).

Any part whose reason is not obvious SHALL have a `# WHY:` comment in two or three
plain lines: what the code does, why it is needed, and the spec ID (requirement,
decision or convention) that explains it when one exists, for example
`# WHY: removed requirements keep their numbers, so never reuse one (REQ-CHANGE-004)`.
Why: the owner reviews the spec, not the code; tags make each part traceable, and
docstrings that explain purpose keep the code readable without the spec open.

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

### CONV-CODE-006: A tag lists all its IDs on one line
`status: active` · `from: REQ-PARSE-004` · `check: speck-check (wrapped-tag)`

An `implements:` or `verifies:` tag SHALL list all its IDs on the same line as the
tag. When the list is long, the line stays long; it is never wrapped onto a second
line.
Why: speck reads only the tag's own line (REQ-PARSE-004), so an ID on a wrapped
line is silently dropped, and one `rg 'implements:.*<ID>'` finds every tag.
