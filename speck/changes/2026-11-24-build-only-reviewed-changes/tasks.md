# Tasks: Build only reviewed changes

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] Add `LoopConfig.review` (tuple, default empty) and parse it in `parse_loop_config`; reject a gate other than `design` or `code` with `ValueError`. REQ-LOOP-012@2, REQ-LOOP-012.5@2, DES-model. Test in `tests/test_progress.py` or a config test.

## Logic
- [x] In `progress.py` add kind `REVIEW`, `WorkItem.gate` (in `key` and `describe`), `review_passed`, and the `review_gates` parameter of `next_work` as in DES-progress. REQ-LOOP-012.1@2, REQ-LOOP-012.2@2, REQ-LOOP-012.3@2, REQ-LOOP-012.4@2, REQ-LOOP-012.5@2. One test per scenario.

## Interface
- [x] Pass `workspace.config.loop.review` to `next_work` in `commands/next.py` and `commands/loop.py` (both call sites); add `gate` to the `speck-next --json` result. REQ-LOOP-012@2, DES-cli.
- [x] Run `speck-check --strict`; update the `[loop]` example in the README or `speck.toml` docs if one lists the keys. REQ-LOOP-012@2.
