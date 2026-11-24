---
id: CHG-2026-11-24-build-only-reviewed-changes
status: done          # draft | approved | in-progress | done | dropped
adds: []
modifies: [REQ-LOOP-012]
removes: []
decisions: []
---
# Build only reviewed changes

## Why

`speck-review` writes a gate report, but nothing makes the loop wait for it. A
change can go from design to code, or to closed, with no review ever run.

## What changes

- New optional `[loop] review = ["design", "code"]` setting. Default: no gates.
- `speck-next` offers a `review` work item (`review CHG-... gate design|code`)
  instead of the change's first task (gate `design`) or instead of
  `close-change` (gate `code`), until `review-<gate>.md` in the change folder
  has `verdict: passed`.
- The `speck-loop` skill learns the `review` kind: run `speck-review <gate>`.
- Two scenarios the user accepted: 012.4 (a `needs-answers` report is not a
  pass) and 012.5 (no gates keeps today's behaviour). REQ-LOOP-012 is now rev 2.

## Out of scope

- A `spec` gate. `speck-review` has one, but REQ-LOOP-012 names only design and code.
- Judging report quality. Only `verdict: passed` in the front matter is read.
- Matching the reviewed commit to the current one (the report's `commit:` field).

## Risks and open questions

- A `needs-answers` report keeps offering `review`; the loop then stops as
  `stuck` after `max_attempts`. The review's own questions (markers, ADRs) are
  the way out, as `speck-review` already says.
- REQ-LOOP-007 lists the `[loop]` keys and omits `review`. Left unchanged here
  to avoid a rev bump; say if you want it listed there too.
