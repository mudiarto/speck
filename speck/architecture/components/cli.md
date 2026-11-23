---
id: DES-cli
status: active
satisfies: [QUAL-001@1, QUAL-002@1, QUAL-003@2, REQ-CHECK-011@1, REQ-PARSE-006@1]
decisions: [ADR-0002]
code: [src/speck/cli.py, src/speck/commands/, bin/speck]
---
# Command line

## Responsibility

The interface layer: argument parsing, printing and exit codes. No logic.

## Interface

- `Output`: the only object that prints. `result(text, **fields)` to stdout,
  `error(message, **details)` to stderr; JSON Lines with `--json`.
- `run_app(app, argv)`: handles `--json`, `--help --json`, and maps cyclopts usage
  errors to exit 2.
- One module per command in `speck/commands/`, exposed as `speck-<name>` console scripts.
- `bin/speck` justlet (put `bin/` on PATH): one recipe per command plus chains such as
  `speck verify` (index, check, matrix).
