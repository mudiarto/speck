---
id: DES-progress
status: active
satisfies: [REQ-LOOP-001@1, REQ-LOOP-002@1, REQ-LOOP-003@3, REQ-LOOP-005@1, REQ-LOOP-006@1, REQ-LOOP-012@2, REQ-DERIVED-010@1, REQ-GRAPH-005@1]
decisions: [ADR-0004, ADR-0007]
code: [src/speck/progress.py]
---
# Progress

## Responsibility

Read-only answers to "how far along is the spec, what blocks it, and what comes
next?" Pure functions over a `Repo` and the text of `tasks.md` files; the
commands print the results and the loop acts on them.

## Interface

- `blocked_ids(repo) -> set[str]`: requirement-level IDs blocked by open or
  proposed ADRs (`affects`) and by markers (`Marker.item_id`, scenario mapped to
  its requirement).
- `requirement_states(repo) -> dict[str, str]`: state of each active requirement
  (REQ-LOOP-001): the first entry of its flags.
- `requirement_flags(repo) -> dict[str, tuple[str, ...]]`: every condition that holds
  for each active requirement, in the order `blocked`, `stale`, `not-designed`,
  `not-built`, `not-verified`; empty when verified (REQ-GRAPH-005).
- `inbox(repo, read_text) -> list[InboxItem]`: what waits on the user (REQ-LOOP-003);
  draft derived requirements are drafts like any other (REQ-DERIVED-010). Draft
  changes are kind `change`; other open changes are kind `open-change`, so the
  user sees which are in flight (REQ-LOOP-003.4); decisions an agent made are kind
  `agent-decision`. These three block nothing (ADR-0018).
- `read_tasks(change, text) -> list[Task]`: `- [ ]` and `- [x]` lines outside code
  fences, with the IDs each names.
- `next_work(repo, read_text, review_gates=()) -> WorkItem` (REQ-LOOP-005,
  REQ-LOOP-012). `review_gates` is `LoopConfig.review`.
- `review_passed(change, gate, read_text) -> bool`: True when the change folder's
  `review-<gate>.md` has front matter `verdict: passed` (REQ-LOOP-012).
- `summary(repo, read_text) -> Summary`: counts per state, inbox items, open changes,
  `complete` (REQ-LOOP-006).

## Data model

See "Derived for the build loop" in DES-domain-model. Open changes are changes
whose status is not `done` or `dropped`, oldest first; their IDs start with the
date, so ID order is age order.

## Behaviour

- **States** (REQ-LOOP-001): `blocked` if in `blocked_ids`; `stale` if any link to
  it or its scenarios has an older pin; `not-designed` if no active design
  satisfies it; `not-built` if no code `implements` it or its scenarios;
  `not-verified` if any scenario is not verified by a test (a test case that
  `covers` it counts, as in `speck check`); else `verified`.
- **Flags** (REQ-GRAPH-005): the same five tests as the states, each evaluated on its own,
  so a requirement that is stale and unbuilt lists both. `requirement_states` returns
  the first flag, or `verified` when there is none, so the two cannot disagree.
- **Blocking a task** (REQ-LOOP-005): a task is blocked when its line holds a
  marker, its change lists it under `stuck:`, or it names an ID (or a scenario of
  one) that is blocked or draft.
- **Next work** picks, in order: first unblocked open task of the oldest open
  change, or `review` at gate `design` for that change when the gate is set and
  not passed; an open change with no unchecked task (`close-change`), or `review`
  at gate `code` when the gate is set and not passed; the workable
  requirements of the first capability file, in file order (`start-change`);
  `blocked` while any question exists; `done`.

WHY questions decide `blocked` rather than requirement states alone: a draft is a
question even though it has no state yet, and the user wants the loop to stop for
it only once nothing else can move.

- **Review gates** (REQ-LOOP-012): a `review` work item names the change and the
  gate. A report that is missing, unreadable, lacks front matter or has any
  `verdict` other than `passed` counts as not passed, so a gate never opens by
  accident. With no gates set, `next_work` behaves as before.

## Trade-offs and limits

- A task names its work through IDs in its text. A task without IDs is never
  blocked, which is right for chores such as "update the README".
