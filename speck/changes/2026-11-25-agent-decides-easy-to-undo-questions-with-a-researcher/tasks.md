# Tasks: Agent decides easy-to-undo questions with a researcher

## Logic
- [ ] `progress.inbox`: list accepted decisions with `decided-by: agent` as kind `agent-decision`, blocking nothing (REQ-LOOP-003@2)
- [ ] `scaffold.plan_accept`: accept a decision with `decided-by: agent` by rewriting that front-matter line to `decided-by: user`; refuse any other decision (REQ-LOOP-004@2)

## Interface
- [ ] `speck-inbox` and `speck-accept` help text name the new case (REQ-LOOP-003@2, REQ-LOOP-004@2)
- [x] `agents/speck-researcher.md` (ADR-0018)
- [x] `speck-architect`, `speck-loop`, `speck-change` hand real choices to the researcher; README lists it (ADR-0018)

## Tests
- [ ] REQ-LOOP-003.2 and REQ-LOOP-004.4; move REQ-LOOP-003.1 and REQ-LOOP-004.1..3 pins to rev 2

## Impact (2026-11-25)

Re-check each file, update it, then move its pin to the current revision.

- [ ] [design] `speck/architecture/components/progress.md:4` satisfies REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [design] `speck/architecture/components/scaffold.md:4` satisfies REQ-LOOP-004@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/progress.py:6` implements REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/progress.py:84` implements REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/progress.py:153` implements REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/scaffold.py:7` implements REQ-LOOP-004@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/scaffold.py:499` implements REQ-LOOP-004@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/accept.py:19` implements REQ-LOOP-004@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/accept.py:50` implements REQ-LOOP-004@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/accept.py:78` implements REQ-LOOP-004@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/inbox.py:18` implements REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/inbox.py:39` implements REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/inbox.py:61` implements REQ-LOOP-003@1 -> @2 (stale-pin)
- [ ] [test] `tests/test_progress.py:119` verifies REQ-LOOP-003.1@1 -> @2 (stale-pin)
- [ ] [test] `tests/test_scaffold.py:79` verifies REQ-LOOP-004.1@1 -> @2 (stale-pin)
- [ ] [test] `tests/test_scaffold.py:91` verifies REQ-LOOP-004.3@1 -> @2 (stale-pin)
- [ ] [test] `tests/test_scaffold.py:101` verifies REQ-LOOP-004.2@1 -> @2 (stale-pin)
