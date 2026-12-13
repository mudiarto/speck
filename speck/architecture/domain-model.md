---
id: DES-DOMAIN_MODEL
status: active
satisfies: [REQ-PARSE-001@3, REQ-PARSE-002@3, REQ-PARSE-003@1, REQ-PARSE-004@1, REQ-DERIVED-001@2, REQ-DERIVED-002@1, REQ-DERIVED-003@1]
---
# Domain model

The entities and rules the requirements rely on. Designs and code build on this first. Every command is a query
over these five types, so they change rarely and carefully.

## Entities

| Entity | Fields | Invariants | Needed by |
| --- | --- | --- | --- |
| `Item` | `id`, `kind`, `title`, `status`, `rev`, `parent_id`, `source` (file, line), `fields` | `id` matches its kind's pattern; `rev >= 1` | REQ-PARSE-001, REQ-PARSE-002, REQ-PARSE-003 |
| `Link` | `source_id` (or none for code/tests), `source` (file, line), `relation`, `target_id`, `pinned_rev` | `target_id` is a well-formed ID; `pinned_rev` is none or >= 1 | REQ-PARSE-003, REQ-PARSE-004 |
| `Marker` | `kind` (needs-clarification), `text`, `source`, `item_id` (the item whose section holds it, or none) | | REQ-CHECK-009, REQ-LOOP-002 |
| `Repo` | `items`, `links`, `markers`, `code_files`, `test_files`, `doc_files`, `definitions` (every place each ID was defined) | built once per run, read-only afterwards | all commands |
| `Finding` | `rule`, `level` (error, warning, info), `message`, `source`, `item_id` | | REQ-CHECK-* |

## Kinds and ID patterns

| Kind | Pattern | Defined by | Statuses |
| --- | --- | --- | --- |
| requirement | `REQ-<CAP>-<NNN>` | heading | active, draft, removed, superseded |
| scenario | `REQ-<CAP>-<NNN>.<n>` | heading under its requirement | inherits; `draft` while proposed |
| quality | `QUAL-<NNN>` | heading | active, draft, removed, superseded |
| goal | `GOAL-<NNN>` | heading, usually in `product/vision.md` | active, draft, removed, superseded |
| convention | `CONV-<AREA>-<NNN>` | heading | active, draft, removed, superseded |
| decision | `ADR-<NNNN>` | front matter `id` | open, proposed, accepted, rejected, superseded |
| design | `DES-<NAME>` | front matter `id` | active, draft, removed, superseded |
| derived | `DES-<NAME>-<NNN>` | heading in its design's file or `<name>/` folder; parent from the ID | active, draft, removed, superseded |
| change | `CHG-<NAME>-<YYYYMMDD>` | front matter `id` | draft, approved, in-progress, done, dropped |
| test-plan | `TP-<NNNN>` | front matter `id` | active, draft, removed |
| test-case | `TP-<NNNN>.<n>` | heading in its test plan | inherits |

All IDs follow one grammar (ADR-0019): `KIND[-NAME][-NUMBERS][@VERSION]`. NAME is
upper case with `_` between words (`CAP`, `AREA` and design names alike); NUMBERS
are digits, and `.` starts a child item.

## Relations

| Relation | Written in | Meaning |
| --- | --- | --- |
| `satisfies` | design front matter | the design delivers this requirement or quality |
| `decisions` | design front matter | the design follows this decision |
| `serves` | requirement status line or capability front matter | the item, or every item in the file, exists for this goal |
| `affects` | ADR front matter | the decision constrains this item |
| `superseded-by` | front matter or status line | this item is replaced by the target |
| `adds`, `modifies`, `removes` | change front matter | what the change does to the spec |
| `covers` | test case bullet | the test case checks this scenario; `none` marks a spec gap (a question), `test-only` an implementation detail tested on purpose |
| `from` | convention or derived requirement status line | the decision that created this rule; for a derived requirement, the requirement, scenario, quality or decision it comes from |
| `implements` | code tag | this code delivers this item |
| `verifies` | test tag | this test proves this scenario or test case |
| `documents` | doc tag | this user doc page explains this item (REQ-PARSE-010) |

## Derived for the build loop

Never stored; computed from the types above on every run (DES-PROGRESS).

| Concept | Fields | Rule |
| --- | --- | --- |
| requirement state | one of `blocked`, `stale`, `not-designed`, `not-built`, `not-verified`, `verified` | first that applies, in this order (REQ-LOOP-001) |
| blocked IDs | set of item IDs | `affects` of open or proposed ADRs, plus the items holding a marker; a scenario maps to its requirement (REQ-LOOP-002) |
| `InboxItem` | `kind`, `item_id`, `text`, `source`, `blocks` | drafts, open ADRs, markers, stuck tasks, `covers: none` test cases (REQ-LOOP-003) |
| `Task` | `change_id`, `source` (tasks.md line), `text`, `done`, `item_ids` | an unchecked `- [ ]` line outside code fences (REQ-LOOP-005) |
| `WorkItem` | `kind` (`task`, `review`, `close-change`, `start-change`, `blocked`, `done`), `change_id`, `task`, `item_ids`, `gate` (for `review`) | REQ-LOOP-005, REQ-LOOP-012 |

## Revisions

A scenario or test case has no revision of its own: it uses its parent's. So
`REQ-TASK-007.2@3` is stale as soon as `REQ-TASK-007` reaches `rev: 4`.

A derived requirement has a parent (its design) but keeps its own revision and
status: it is a promise of its own, and the design's front matter has no `rev`
(REQ-DERIVED-002). `owner_id_of` names the item whose revision and status count:
the parent for scenarios and test cases, the item itself otherwise.
