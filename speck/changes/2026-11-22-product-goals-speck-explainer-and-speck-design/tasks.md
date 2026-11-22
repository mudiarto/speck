# Tasks: Product goals, speck-explainer and speck-design

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `Kind.GOAL` (`GOAL-NNN`) and the `serves` link key (REQ-PARSE-008)

## Logic
- [x] `queries.file_goal_ids`; goals in `context` (REQ-TRACE-002@2)
- [x] `scaffold.plan_new_goal` and `templates/goal.md` (REQ-CHANGE-004.3)

## Interface
- [x] `speck-new goal "Title"`

## Skills and templates
- [x] New skills speck-explainer and speck-design; speck-architect keeps system-level work
- [x] speck-author links goals when they exist; init vision explains optional goals
- [x] speck's own vision gets GOAL-001 to 004; each capability `serves` one

## Impact (2026-11-22)

Re-check each file, update it, then move its pin to the current revision.

- [x] [design] `speck/architecture/components/queries.md:4` satisfies REQ-TRACE-002@1 -> @2 (stale-pin)
- [x] [logic] `src/speck/queries.py:6` implements REQ-TRACE-002@1 -> @2 (stale-pin)
- [x] [interface] `src/speck/commands/context.py:19` implements REQ-TRACE-002@1 -> @2 (stale-pin)
- [x] [test] `tests/test_queries.py:37` verifies REQ-TRACE-002.1@1 -> @2 (stale-pin)
