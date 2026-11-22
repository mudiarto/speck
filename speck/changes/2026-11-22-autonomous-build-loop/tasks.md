# Tasks: Autonomous build loop

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Design
- [x] DES-progress and DES-loop; DES-model, DES-scaffold and DES-cli satisfy the new requirements

## Data
- [x] `Marker.item_id`: the item whose section holds the marker (REQ-LOOP-002)
- [x] `LoopConfig` in `Config`, read from `[loop]` (REQ-LOOP-007)

## Logic
- [x] `progress.py`: requirement states, blocked IDs, questions, tasks, next work, status (REQ-LOOP-001, REQ-LOOP-002, REQ-LOOP-003, REQ-LOOP-005, REQ-LOOP-006)
- [x] `scaffold.plan_accept` and `scaffold.plan_mark_stuck` (REQ-LOOP-004, REQ-LOOP-010)
- [x] `loop.py`: one loop over injected runners, prompt, attempts, journal records (REQ-LOOP-008, REQ-LOOP-009, REQ-LOOP-010, REQ-LOOP-011)

## Interface
- [x] `speck-next`, `speck-questions`, `speck-accept`, `speck-status`, `speck-loop` and `bin/speck` recipes
- [x] Skills: new `speck-loop`; `speck-change`, `speck-design`, `speck-guide` follow the approval policy
- [x] README: running the loop and agent permissions

## Tests
- [x] One test per scenario of REQ-LOOP-001 to REQ-LOOP-011
