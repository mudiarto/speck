---
gate: code
change: CHG-2026-11-24-build-only-reviewed-changes
date: 2026-11-24
commit: 993d762 + uncommitted working tree
verdict: passed
reviewers: [egm-codebase-details]
not_run: [code-review, security-review]
---
# Review: code gate for CHG-2026-11-24-build-only-reviewed-changes

## Checks
- speck-check --strict: 0 errors, 0 warnings.
- speck-impact: nothing stale.
- ruff format and check, pyrefly (0 errors), pytest: all pass.

## Findings
No blocking findings. Scenarios REQ-LOOP-012.1 to .5 are met and tested.
1. [should] review_passed catches only OSError (progress.py). Dismissed: Workspace.read_text decodes with errors="replace", so it cannot raise UnicodeDecodeError.
2. [nit] loop_command implements line lacked REQ-LOOP-012@2. Fixed.
3. [nit] No test of the --json gate key. Fixed (test_speck_next_reads_the_review_gates_from_speck_toml).
4. [nit] DES-progress lists read_tasks(change, text); code takes (change_id, path, text). Pre-existing, not part of this change.
5. [nit] Proposal called 012.4 and 012.5 drafts. Fixed.
6. [nit] A bare string for review gave a confusing error. Fixed: now a TypeError, with a test.

## Dismissed
- Finding 1, settled by the read_text behaviour above.
