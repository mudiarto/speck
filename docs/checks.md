<!-- documents: REQ-CHECK-001@1, REQ-CHECK-002@1, REQ-CHECK-003@1, REQ-CHECK-004@1, REQ-CHECK-005@1, REQ-CHECK-006@2 -->
<!-- documents: REQ-CHECK-007@1, REQ-CHECK-008@1, REQ-CHECK-009@2, REQ-CHECK-010@1, REQ-CHECK-011@1, REQ-CHECK-012@1 -->
<!-- documents: REQ-CHECK-013@1, REQ-CHECK-014@1, REQ-CHECK-015@1, REQ-CHECK-016@1, REQ-CHECK-017@1 -->
<!-- documents: REQ-DERIVED-003@1, REQ-DERIVED-004@1, REQ-DERIVED-005@1, REQ-DERIVED-006@1, REQ-DERIVED-007@1 -->
<!-- documents: REQ-DERIVED-008@1 -->
# Checks

`speck check` reads the spec, the code, the tests and the user docs. Then it
reports each problem as a **finding**. Each finding has a level:

| Level | Meaning | Exit code |
| --- | --- | --- |
| error | Something is wrong. Fix it. | 1 |
| warning | Something is missing or old. Fix it before you finish. | 0, or 1 with `--strict` |
| info | Something waits for a person, such as an open question. | 0 |

Each line names the rule, the file and line, and the problem:

```text
error   stale-pin   src/app/store.py:3  implements REQ-TASK-007@2, but its current revision is 3
```

## Format

| Rule | Level | Meaning | Fix |
| --- | --- | --- | --- |
| `format-outdated` | error | The repo is in an older speck format. No other check runs. | Use the `speck-migrate` skill. See [Format versions](formats.md). |
| `format-newer` | error | The repo is in a newer format than your speck reads. | Update speck: `just update` in the speck clone. |

## Links

| Rule | Level | Meaning | Fix |
| --- | --- | --- | --- |
| `duplicate-id` | error | Two places define the same ID. | Give one of them a new ID with `speck new`. |
| `dangling-link` | error | A link points to an ID that does not exist. | Correct the typo, or write the missing item. |
| `retired-link` | error | Live work points to a removed, superseded or rejected item. | Point to the replacement, or remove the link. |
| `stale-pin` | error | A design, code or test pins an old revision. | Check it against the new promise, then move the pin. |
| `stale-doc` | warning | A user doc pins an old revision. | Update the page, then move the pin. |

## Coverage

| Rule | Level | Meaning | Fix |
| --- | --- | --- | --- |
| `no-scenario` | error | A requirement has no scenario. | Add at least one GIVEN, WHEN, THEN scenario. |
| `not-designed` | warning | No active design satisfies an active requirement. | Add it to a design's `satisfies:` list. |
| `not-built` | warning | No code implements an active requirement. | Add `implements:` on the code that delivers it, or build it. |
| `not-verified` | warning | No test verifies an active scenario. | Write a test with `# verifies: <scenario>@<rev>`. |
| `untraced-code` | warning | A code file has no `implements:` tag. | Add the tag to the module docstring or header. |

speck does not report a function without a tag, because it cannot tell a helper
from code with a forgotten tag. It starts from the spec instead: a requirement
that no code names is `not-built`. One tag is enough to pass, so review still
matters.

## Tags

| Rule | Level | Meaning | Fix |
| --- | --- | --- | --- |
| `wrapped-tag` | warning | A line after a tag holds only IDs. speck does not read them. | Write the tag again at the start of that line. |
| `long-tag` | warning | A tag line is longer than `tag_line_length` and has more than one ID. | Run `speck fmt --write`, or split it by hand: write the tag again on a new line. |
| `unsorted-ids` | warning | The IDs of a tag or a front matter list are out of ID order or repeat, or a tag on several lines has more than one kind on a line. | Run `speck fmt --write`. |

## Decisions

| Rule | Level | Meaning | Fix |
| --- | --- | --- | --- |
| `incomplete-decision` | error | An accepted decision has no Decision or Confirmation section, or a superseded one names no replacement. | Add the missing section, or `superseded-by:`. |

## Derived requirements

A derived requirement is a rule that a design adds, such as `DES-STORE-002`.

| Rule | Level | Meaning | Fix |
| --- | --- | --- | --- |
| `untraced-derived` | error | It has no `from:` link to a requirement, scenario, quality or decision. | Add the `from:` link. |
| `orphan-derived` | error | Its design does not exist or is not active. | Move it to an active design. |
| `incomplete-supersede` | error | It is superseded but names no replacement. | Add `superseded-by:`. |
| `not-built` | warning | No code implements it. | Add `implements:` on the code that keeps the rule. |
| `not-verified` | warning | No test verifies it. | Write a test with `# verifies:`. |
| `promote-candidate` | info | Several items rely on it. | Think about making it a requirement. |

## Open items

| Rule | Level | Meaning |
| --- | --- | --- |
| `needs-clarification` | info | The spec has a `[NEEDS CLARIFICATION: ...]` marker. |
| `open-decision` | info | A decision is still `open` or `proposed`. |
| `spec-gap` | info | A test case has `covers: none`: it tests something the spec does not say. |

These do not fail the check. `speck inbox` lists them, with what each one blocks.

Next: [Skills and agents](skills.md).
