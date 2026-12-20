<!-- documents: REQ-CHANGE-004@3, REQ-CHECK-008@1, REQ-CHECK-012@1, REQ-CHECK-013@1, REQ-CHECK-015@1 -->
<!-- documents: REQ-DERIVED-001@2, REQ-DERIVED-007@1, REQ-PARSE-001@3, REQ-PARSE-002@3, REQ-PARSE-003@1 -->
<!-- documents: REQ-PARSE-004@1, REQ-PARSE-007@2, REQ-PARSE-010@1 -->
<!-- documents: ADR-0001, ADR-0003, ADR-0019 -->
<!-- documents: CONV-CODE-006, CONV-CODE-008, CONV-DOC-001 -->
# IDs and links

Every item in the spec has an ID. Designs, code, tests and docs use the ID to
point to the item. This page explains how IDs look, how to write them and how to
link to them.

## The ID grammar

All IDs follow one grammar (ADR-0019):

```text
KIND[-NAME][-NUMBERS][@VERSION]
```

| Part | Rule | Example |
| --- | --- | --- |
| KIND | The kind of item, in capitals. | `REQ` |
| NAME | Capital letters and digits. Join words with `_`. | `TASK`, `DOMAIN_MODEL` |
| NUMBERS | Digits. A `.` starts a child item. | `007`, `007.2` |
| VERSION | The revision you point at. Use it only in links. | `@2` |

An ID has a NAME, or NUMBERS, or both. A `-` only separates parts. IDs are case
sensitive.

## The kinds

| Kind | What it is | Shape | Example | Where it lives |
| --- | --- | --- | --- | --- |
| `GOAL` | Why the product exists | NUMBERS | `GOAL-001` | `speck/product/vision.md` |
| `REQ` | A requirement: one promise | NAME-NUMBERS | `REQ-TASK-007` | `speck/specs/<capability>.md` |
| `REQ` + `.n` | A scenario of a requirement | NAME-NUMBERS | `REQ-TASK-007.2` | under its requirement |
| `QUAL` | A quality requirement, such as speed | NUMBERS | `QUAL-001` | `speck/architecture/overview.md` |
| `DES` | A component design | NAME | `DES-STORE` | `speck/architecture/components/store.md` |
| `DES` + number | A rule that a design adds (a derived requirement) | NAME-NUMBERS | `DES-STORE-002` | in its design file |
| `ADR` | A decision, or an open question | NUMBERS | `ADR-0019` | `speck/decisions/` |
| `CONV` | A convention: a standing rule for code or docs | NAME-NUMBERS | `CONV-CODE-001` | `speck/conventions/<area>.md` |
| `TP` | A test plan, beyond the scenarios | NUMBERS | `TP-0001`, `TP-0001.1` | `speck/tests/` |
| `CHG` | A change; the number is its date | NAME-NUMBERS | `CHG-LATE_COMPLETION-20261210` | `speck/changes/<date>-<name>/` |

Each kind allows only its own shapes. So a word such as `ADR-FOO` is not an ID,
and speck does not read it as one.

Do not choose numbers yourself. `speck new` picks the next free ID for you, for
example `speck new req TASK "Recurring tasks"`. A number is never used again,
even when its item is removed.

## How to define an item

Most items are defined by a Markdown heading. A status line follows it:

```markdown
### REQ-TASK-007: Recurring tasks
`status: active` · `rev: 2` · `priority: must`

WHEN the user completes a recurring task, the system SHALL create the next one.

#### REQ-TASK-007.1: Daily task
- GIVEN a daily task "water plants"
- WHEN the user completes it
- THEN a new task "water plants" exists for tomorrow
```

Designs, decisions, changes and test plans are whole files. They are defined by
front matter at the top of the file:

```markdown
---
id: DES-STORE
status: active
satisfies: [REQ-TASK-007@2]
---
```

The `status` of most items is `draft`, `active`, `removed`, `superseded` or
`rejected`. Decisions use `open`, `proposed`, `accepted`, `rejected` or
`superseded`. Changes use `draft`, `approved`, `in-progress`, `done` or `dropped`.

## Revisions and pins

A requirement has a revision, `rev`. It starts at 1. Increase it when the promise
changes. Do not increase it for a typo or a clearer sentence.

A link can name the revision that it was written for. This is a **pin**:
`REQ-TASK-007@2`. A scenario has the revision of its requirement, so you pin
`REQ-TASK-007.1@2`.

When a requirement goes from rev 2 to rev 3, every pin `@2` becomes stale:

- A stale pin in a design, code or a test is a `stale-pin` error.
- A stale pin in a user doc is a `stale-doc` warning.
- `speck impact CHG-...` lists all of them as the change's to-do list.

Check each stale place against the new promise. Then move its pin to `@3`, even
if nothing else changed. The new pin records "checked" (ADR-0003).

## How to link

| From | Write | Example |
| --- | --- | --- |
| A design | `satisfies:` and `decisions:` in front matter | `satisfies: [REQ-TASK-007@2]` |
| Code | an `implements:` tag on its own line, in the docstring or comment of the code that delivers the item | `implements: REQ-TASK-007@2` |
| A test | a `verifies:` tag in a comment | `# verifies: REQ-TASK-007.1@2` |
| A user doc | a `documents:` tag in an HTML comment | see [User docs](#user-docs) |
| Prose in the spec | the plain ID | "This follows ADR-0003." |

In prose, an ID inside backticks is an example. speck does not count it as a link.

The tag of the module names the design of the file (`implements: DES-STORE`). The tag
of a function, class or constant names the requirement that it delivers. The tag of
the module need not list that requirement. To see all that a file delivers, run
`rg 'implements:' <file>`.

A code comment can name an ID in its text to explain a reason. You can search for
it, but speck does not track it. Do not write a pin there.

### Long tags

speck reads only the line that holds the tag. Do not wrap the IDs onto the next
line: speck would not see them, and `speck check` warns `wrapped-tag`. To split a
long tag, write the tag again on the next line (CONV-CODE-006):

```python
def save_task(task: Task) -> None:
    """Store one task.

    implements: REQ-TASK-001@1, REQ-TASK-002@1
    implements: REQ-TASK-007@2
    """
```

Set `tag_line_length` in `speck.toml` to get a `long-tag` warning for a tag line
that is too long. See [Settings](settings.md).

### ID order

Keep the IDs of a tag, a front matter list, and a link on a status line (such as
`` `from: ADR-0002, ADR-0012` ``) in **ID order** (CONV-CODE-008):

1. By kind: GOAL, REQ, DES, ADR, TP, CONV, QUAL, CHG.
2. Then by NAME, in alphabetical order.
3. Then by NUMBERS, as numbers: `REQ-TASK-002` comes before `REQ-TASK-010`.

Do not write the same reference twice. When a tag needs more than one line, put
one kind on each line, as in the example above. You do not need to sort by hand:
`speck fmt --write` does it, and `speck check` warns `unsorted-ids` when a list is
out of order.

## User docs

User docs, such as this guide, follow the spec too. Each page names the items
that it explains in a tag at its top, inside an HTML comment, so the tag is not
shown on GitHub:

```markdown
<!-- documents: REQ-CHECK-008@1 -->
```

speck reads this tag only in the doc files (`docs/**/*.md` by default). When a
pinned requirement gets a new revision, `speck check` warns `stale-doc` and
`speck impact` lists the page after the tests. Update the page, then move the
pin. A doc tag does not count as code: a requirement with only a doc page is
still "not built".

Next: [A change from start to end](workflow.md).
