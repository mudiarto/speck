# Tasks: List open changes in speck-inbox

## Logic
- [x] `progress.inbox`: list open changes that are not drafts as kind `open-change`, with their status, blocking nothing (REQ-LOOP-003@3, DES-progress)

## Interface
- [x] `speck-inbox` help names open changes (REQ-LOOP-003@3)
- [x] `speck-inbox` prints each entry as a labelled block after a divider; JSON unchanged (REQ-LOOP-003@3)

## Tests
- [x] REQ-LOOP-003.4 and REQ-LOOP-003.5; move the other REQ-LOOP-003 pins to rev 3

## Impact (2026-11-25)

Re-check each file, update it, then move its pin to the current revision.

- [x] [design] `speck/architecture/components/progress.md:4` satisfies REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [data] `src/speck/model.py:103` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [logic] `src/speck/progress.py:6` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [logic] `src/speck/progress.py:84` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [logic] `src/speck/progress.py:153` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [interface] `src/speck/commands/inbox.py:19` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [interface] `src/speck/commands/inbox.py:40` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [interface] `src/speck/commands/inbox.py:62` implements REQ-LOOP-003@2 -> @3 (stale-pin)
- [x] [test] `tests/test_progress.py:119` verifies REQ-LOOP-003.1@2 -> @3 (stale-pin)
- [x] [test] `tests/test_progress.py:278` verifies REQ-LOOP-003.2@2 -> @3 (stale-pin)
- [x] [test] `tests/test_progress.py:293` verifies REQ-LOOP-003.3@2 -> @3 (stale-pin)
