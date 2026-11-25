# Tasks: List open changes in speck-status

## Logic
- [ ] `progress.Summary` carries the open changes (ID, status, title), oldest first (REQ-LOOP-006@2, DES-progress)

## Interface
- [ ] `speck-status` prints one line per open change below its count; `--json` adds `open_changes` (REQ-LOOP-006@2)

## Tests
- [ ] REQ-LOOP-006.2; move REQ-LOOP-006.1 pins to rev 2

## Impact (2026-11-25)

Re-check each file, update it, then move its pin to the current revision.

- [ ] [design] `speck/architecture/components/progress.md:4` satisfies REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/progress.py:6` implements REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/progress.py:545` implements REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [logic] `src/speck/progress.py:569` implements REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/status.py:16` implements REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/status.py:37` implements REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [interface] `src/speck/commands/status.py:61` implements REQ-LOOP-006@1 -> @2 (stale-pin)
- [ ] [test] `tests/test_progress.py:188` verifies REQ-LOOP-006.1@1 -> @2 (stale-pin)
