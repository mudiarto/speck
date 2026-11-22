---
id: CHG-2026-11-22-speck-v0-1
status: in-progress
adds: [REQ-PARSE-001, REQ-PARSE-002, REQ-PARSE-003, REQ-PARSE-004, REQ-PARSE-005, REQ-PARSE-006, REQ-PARSE-007, REQ-CHECK-001, REQ-CHECK-002, REQ-CHECK-003, REQ-CHECK-004, REQ-CHECK-005, REQ-CHECK-006, REQ-CHECK-007, REQ-CHECK-008, REQ-CHECK-009, REQ-CHECK-010, REQ-CHECK-011, REQ-TRACE-001, REQ-TRACE-002, REQ-TRACE-003, REQ-CHANGE-001, REQ-CHANGE-002, REQ-CHANGE-003, REQ-CHANGE-004, REQ-CHANGE-005]
modifies: []
removes: []
decisions: [ADR-0001, ADR-0002, ADR-0003, ADR-0004]
---
# speck v0.1

## Why

Give the owner a spec-first workflow where Markdown docs are the interface to
agent-built code, and a tool that proves the docs and the code still agree.

## What changes

- First version of the spec format, the shared library, eight commands, the
  `speck` justlet and three skills.
- speck's own spec lives in `speck/` and is checked by speck itself.

## Out of scope

- Editor integration, HTML publishing, non-Python tag syntaxes beyond `#` and `//`
  comments and docstrings.

## Risks and open questions

- The YAML subset may be too small for some front matter; revisit after the first
  real app.
