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

## Proposals while building (2026-11-23)
- [x] Draft scenarios are not `not-verified` (REQ-CHECK-006) and are questions (REQ-LOOP-003)
- [x] `covers: test-only` is not a spec gap (REQ-CHECK-009)
- [x] `speck accept` of a draft scenario raises its requirement's rev (REQ-LOOP-004)
- [x] Tasks naming a draft scenario wait; its requirement's other tasks go on (REQ-LOOP-005)
- [x] Skills: speck-loop and speck-change say how to propose a gap found while building

## Impact (2026-11-23)

Re-check each file, update it, then move its pin to the current revision.

- [x] [design] `speck/architecture/components/parser.md:4` satisfies REQ-PARSE-002@1 -> @2 (stale-pin)
- [x] [design] `speck/architecture/components/rules.md:4` satisfies REQ-CHECK-006@1 -> @2 (stale-pin)
- [x] [design] `speck/architecture/components/rules.md:4` satisfies REQ-CHECK-009@1 -> @2 (stale-pin)
- [x] [design] `speck/architecture/domain-model.md:4` satisfies REQ-PARSE-002@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:6` implements REQ-PARSE-002@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:252` implements REQ-PARSE-002@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:302` implements REQ-PARSE-002@1 -> @2 (stale-pin)
- [x] [logic] `src/speck/rules.py:6` implements REQ-CHECK-006@1 -> @2 (stale-pin)
- [x] [logic] `src/speck/rules.py:6` implements REQ-CHECK-009@1 -> @2 (stale-pin)
- [x] [logic] `src/speck/rules.py:113` implements REQ-CHECK-006@1 -> @2 (stale-pin)
- [x] [logic] `src/speck/rules.py:175` implements REQ-CHECK-009@1 -> @2 (stale-pin)
- [x] [test] `tests/test_parse.py:47` verifies REQ-PARSE-002.1@1 -> @2 (stale-pin)
- [x] [test] `tests/test_parse.py:53` verifies REQ-PARSE-002.2@1 -> @2 (stale-pin)
- [x] [test] `tests/test_rules.py:53` verifies REQ-CHECK-006.1@1 -> @2 (stale-pin)
- [x] [test] `tests/test_rules.py:81` verifies REQ-CHECK-009.1@1 -> @2 (stale-pin)
