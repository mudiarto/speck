---
id: DES-rules
status: active
satisfies: [REQ-CHECK-001@1, REQ-CHECK-002@1, REQ-CHECK-003@1, REQ-CHECK-004@1, REQ-CHECK-005@1, REQ-CHECK-006@1, REQ-CHECK-007@1, REQ-CHECK-008@1, REQ-CHECK-009@1, REQ-CHECK-010@1]
decisions: [ADR-0003]
code: [src/speck/rules.py]
---
# Integrity rules

## Responsibility

Pure functions from `Repo` to `Finding`s. One function per rule, listed in `RULES`,
so a new rule is one function plus one line.

## Interface

`check(repo) -> list[Finding]`, sorted by level, then file, then line.

## Behaviour

| Rule | Level | Requirement |
| --- | --- | --- |
| `duplicate-id` | error | REQ-CHECK-001 |
| `dangling-link` | error | REQ-CHECK-002 |
| `retired-link` | error | REQ-CHECK-003 |
| `no-scenario` | error | REQ-CHECK-004 |
| `not-designed` | warning | REQ-CHECK-005 |
| `not-verified` | warning | REQ-CHECK-006 |
| `incomplete-decision` | error | REQ-CHECK-007 |
| `stale-pin` | error | REQ-CHECK-008 |
| `needs-clarification`, `open-decision`, `spec-gap` | info | REQ-CHECK-009 |
| `untraced-code` | warning | REQ-CHECK-010 |

Links from retired items are ignored by `retired-link` and `stale-pin`: history may
point at history.

## Trade-offs and limits

`not-verified` counts tags only. It cannot know whether the test really proves
the scenario; review still matters.
