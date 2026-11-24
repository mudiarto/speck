---
gate: code
change: CHG-2026-11-24-add-speck-done-command
date: 2026-11-24
commit: f55ecf3 + uncommitted working tree
verdict: passed
reviewers: [egm-codebase-details]
not_run: [code-review, security-review]
---
# Review: code gate for CHG-2026-11-24-add-speck-done-command

## Checks
- ruff format and check, pyrefly (0 errors), pytest, speck-check --strict: all pass (re-run after the fixes below).
- speck-done on this change with --dry-run: exit 0; the bin/speck recipe gives the same result.
- The reviewer did not run the mechanical checks; the author did.

## Findings
No blocking findings. Scenarios REQ-CHANGE-007.1 to .7 are met and tested.
1. [should] scaffold.py module `implements:` lacked REQ-CHANGE-007@1. Fixed.
2. [nit] apply_writes docstring and `implements:` did not name plan_close_change. Fixed.
3. [nit] done.py IO CONTRACT said stderr holds "a one-line result". Fixed.
4. [nit] Code planned the edit before the stale and check steps; the design said after. Fixed in the design text (refusals about the proposal come first, which breaks no scenario).
5. [nit] An unreadable proposal raised a traceback. Fixed: OSError on read gives exit 1. `Returns:` section added.

## Dismissed
- None.
