---
id: DES-RULES
status: active
satisfies: [REQ-CHECK-001@1, REQ-CHECK-002@1, REQ-CHECK-003@1, REQ-CHECK-004@1, REQ-CHECK-005@1, REQ-CHECK-006@2, REQ-CHECK-007@1, REQ-CHECK-008@1, REQ-CHECK-009@2, REQ-CHECK-010@1, REQ-CHECK-012@1, REQ-CHECK-013@1, REQ-CHECK-014@1, REQ-CHECK-015@1, REQ-CHECK-016@1, REQ-CHECK-017@1, REQ-DERIVED-002@1, REQ-DERIVED-003@1, REQ-DERIVED-004@1, REQ-DERIVED-005@1, REQ-DERIVED-006@1, REQ-DERIVED-007@1, REQ-DERIVED-008@1]
decisions: [ADR-0003, ADR-0008]
code: [src/speck/rules.py]
---
# Integrity rules

## Responsibility

Pure functions from `Repo` to `Finding`s. One function per rule, listed in `RULES`,
so a new rule is one function plus one line.

## Interface

`check(repo) -> list[Finding]`, sorted by level, then file, then line.

`format_mismatch(repo_format) -> Finding | None`: `format-outdated` or
`format-newer` (errors, REQ-CHECK-014) when the repo's format is not `FORMAT`. Not
in `RULES`: the caller reports it alone, because in another format the other
rules' findings mislead (ADR-0020).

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
| `wrapped-tag` | warning | REQ-CHECK-012 |
| `long-tag` | warning | REQ-CHECK-013 |
| `stale-doc` | warning | REQ-CHECK-015 |
| `unsorted-ids` | warning | REQ-CHECK-016 |
| `not-built` | warning | REQ-CHECK-017 |
| `untraced-derived` | error | REQ-DERIVED-003 |
| `orphan-derived` | error | REQ-DERIVED-004 |
| `not-built` (derived) | warning | REQ-DERIVED-005 |
| `not-verified` (derived) | warning | REQ-DERIVED-006 |
| `incomplete-supersede` | error | REQ-DERIVED-007 |
| `promote-candidate` | info | REQ-DERIVED-008 |

Derived requirements are judged by their own status and revision, never their
design's (`owner_id_of`). A `retired-link` to a superseded item names its
`superseded-by` replacement (REQ-DERIVED-007).

Links from retired items are ignored by `retired-link` and `stale-pin`: history may
point at history.

`stale-pin` skips `documents` links from user docs; `stale-doc` reports them as
a warning instead, because an old page misleads readers but does not break the
code (REQ-CHECK-015). `dangling-link` and `retired-link` judge them like any link.

## Derived requirements

### DES-RULES-001: Only spec promises count as sharing
`status: active` | `rev: 1` | `from: REQ-DERIVED-008`

`promote-candidate` counts links from requirements, scenarios, designs and
derived requirements of another design. Links from decisions, changes, test
plans and code do not count: a decision may discuss a rule and a change lists
what it touches without anyone relying on the rule.

## Trade-offs and limits

`not-verified` and `not-built` count tags only. They cannot know whether the test
really proves the scenario, or whether the tagged code delivers all of the
requirement; review still matters.
