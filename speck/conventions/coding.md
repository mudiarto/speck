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
`status: active` · `from: ADR-0001` · `check: speck-check`

Every module docstring SHALL carry an `implements:` tag naming the design and
requirements it delivers, and every public function SHOULD carry one too. Any
part whose reason is not obvious SHALL have a `# WHY:` comment that gives the
reason in plain words and then cites the spec ID (requirement, decision or
convention) that explains it when one exists, for example
`# WHY: removed requirements keep their numbers, so never reuse one (REQ-CHANGE-004)`.
Why: the owner reviews the spec, not the code; tags make each part traceable.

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
