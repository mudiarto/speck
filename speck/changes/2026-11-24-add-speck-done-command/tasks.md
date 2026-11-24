# Tasks: Add speck-done command

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Logic
- [x] `scaffold.plan_close_change`: pure edit of the `status:` value (REQ-CHANGE-007@1, DES-scaffold)

## Interface
- [x] `commands/done.py` and the `speck-done` script in pyproject.toml (REQ-CHANGE-007@1, DES-cli)
- [x] `done` recipe in `bin/speck` calls `speck-done "$@"`
- [x] speck-loop `close-change` row and speck-change section 5: drop the manual status step

## Tests
- [x] `tests/test_done.py`: one test per scenario REQ-CHANGE-007.1 to .7
