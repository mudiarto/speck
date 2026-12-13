---
id: DES-CLI
status: active
satisfies: [REQ-CHANGE-007@1, REQ-CHECK-011@1, REQ-CHECK-014@1, REQ-GRAPH-001@1, REQ-PARSE-006@1, REQ-PICK-007@2, QUAL-001@1, QUAL-002@1, QUAL-003@2]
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
- `speck-check` asks `rules.format_mismatch(config.format)` first; on a mismatch it
  prints that one error and runs no other rule (REQ-CHECK-014).
- `bin/speck` justlet (put `bin/` on PATH): one recipe per command plus chains such as
  `speck verify` (index, check, matrix).

## Close command

`speck-done CHG-...` (REQ-CHANGE-007) runs in this order and stops at the first
failure, exit 1: the change exists and has a `proposal.md`; `plan_close_change`
accepts it (not already done, has a `status:` line); `queries.impact` is empty (the stale items are printed); `rules.check` with
strict has no failure; then `apply_writes` carries out the planned edit.
`--dry-run` stops before `apply_writes`. Its help names the status edit (QUAL-003).
`bin/speck done` calls it, so the recipe and the command cannot drift apart.

## Viewer commands

`speck-graph` (REQ-GRAPH-001) and `speck-browse` (REQ-PICK-007) are console scripts and
`bin/speck` recipes like the others. `speck-browse` is the one command that hands the
terminal to another program (`fzf`, then the editor), so it does not print through
`Output` while fzf runs; its errors still go through `Output.error` and exit 1.
