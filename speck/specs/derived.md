---
capability: DERIVED
title: Derived requirements
serves: [GOAL-002, GOAL-004]
---
# Derived requirements

## Purpose

Track the rules a design adds on top of the user's requirements (ADR-0008), so
that each one is built, tested by name, and goes stale in code and tests when it
changes, without growing the main spec.

A derived requirement lives in its design's file or folder, has an ID that starts with
its design's ID (`DES-STORE-001`), keeps its number for life, and links up to the
requirement, quality or decision it comes from. In the examples below the design
`DES-STORE` is the file `speck/architecture/components/store.md`; when it
grows, the folder `speck/architecture/components/store/` beside it holds more
files such as `models.md`, diagrams and images (ADR-0010).

A derived requirement says what must stay true and why, never how: two different
correct implementations must both be able to satisfy it, and a test must be able
to check it. Algorithm steps and internal structure stay in the code as
`# WHY:` comments (ADR-0008, "Where to stop").

## Requirements

### REQ-DERIVED-001: Derived requirements are defined by headings
`status: active` | `rev: 2` | `priority: must`

WHEN any Markdown file under the spec folder contains a heading
`<design ID>-<NNN>: <title>`, with at least three digits (ADR-0019), speck SHALL record a derived requirement with that
ID and title, whose parent is the design named by the ID, whichever file of the
spec folder holds the heading.

#### REQ-DERIVED-001.1: In the design's index
- GIVEN `store.md` with front matter `id: DES-STORE` and a heading `### DES-STORE-001: Cache expires after 5 minutes`
- WHEN the docs are parsed
- THEN an item `DES-STORE-001` of kind derived with parent `DES-STORE` and title "Cache expires after 5 minutes" is recorded

#### REQ-DERIVED-001.2: In another file of the design's folder
- GIVEN `store/models.md` with no front matter and a heading `### DES-STORE-004: Task IDs are case-insensitive`
- WHEN the docs are parsed
- THEN an item `DES-STORE-004` of kind derived with parent `DES-STORE` is recorded

#### REQ-DERIVED-001.3: Mentioned in prose
- GIVEN the line `This follows DES-STORE-001.` as prose under `REQ-TASK-007`
- WHEN the docs are parsed
- THEN a `mentions` link to `DES-STORE-001` is recorded, and none to `DES-STORE`

#### REQ-DERIVED-001.4: Pinned in code
- GIVEN `src/store.py` containing `implements: DES-STORE-001@2`
- WHEN the repo is parsed
- THEN an `implements` link to `DES-STORE-001` pinned at revision 2 is recorded

### REQ-DERIVED-002: Metadata and revision
`status: active` | `rev: 1` | `priority: must`

WHEN a derived requirement's heading is followed by a status line, speck SHALL
read its `status`, `rev` and links the same way as a requirement's
(REQ-PARSE-002), with the same defaults, so that a link pinned to an older
revision of a derived requirement is a stale pin (REQ-CHECK-008).

#### REQ-DERIVED-002.1: Status line
- GIVEN `### DES-STORE-001: Cache expires after 5 minutes` followed by `` `status: active` | `rev: 2` | `from: REQ-TASK-007` ``
- WHEN the docs are parsed
- THEN `DES-STORE-001` has status `active`, revision 2, and a `from` link to `REQ-TASK-007`

#### REQ-DERIVED-002.2: Revised after code was written
- GIVEN `DES-STORE-001` at `rev: 3` and `src/store.py` containing `implements: DES-STORE-001@2`
- WHEN the user runs `speck-check`
- THEN an error `stale-pin` reports revision 2 against current revision 3

#### REQ-DERIVED-002.3: Impact of a changed derived requirement
- GIVEN a change with `modifies: [DES-STORE-001]`, `DES-STORE-001` at `rev: 3`, and a test tagged `verifies: DES-STORE-001@2`
- WHEN the user runs `speck-impact` for that change
- THEN the test file is listed as impacted

### REQ-DERIVED-003: Derived requirements trace up
`status: active` | `rev: 1` | `priority: must`

IF an active derived requirement has no `from` link to a requirement, scenario,
quality requirement or decision, THEN speck SHALL report an error
`untraced-derived`.

#### REQ-DERIVED-003.1: No origin
- GIVEN an active `DES-STORE-002` whose status line has no `from`
- WHEN the user runs `speck-check`
- THEN an error `untraced-derived` names `DES-STORE-002` and the exit code is 1

#### REQ-DERIVED-003.2: Origin is not a promise
- GIVEN an active `DES-STORE-002` with `from: GOAL-001` only
- WHEN the user runs `speck-check`
- THEN an error `untraced-derived` names `DES-STORE-002`

#### REQ-DERIVED-003.3: Origin is a decision
- GIVEN an active `DES-STORE-002` with `from: ADR-0003`
- WHEN the user runs `speck-check`
- THEN no `untraced-derived` error names `DES-STORE-002`

### REQ-DERIVED-004: Derived requirements belong to a design
`status: active` | `rev: 1` | `priority: must`

IF a derived requirement's ID names a design that is not defined, THEN speck
SHALL report an error `orphan-derived` with the file and line of its heading.

#### REQ-DERIVED-004.1: Design missing
- GIVEN a heading `### DES-CACHE-001: Evict oldest first` and no design `DES-CACHE`
- WHEN the user runs `speck-check`
- THEN an error `orphan-derived` names `DES-CACHE-001` and its file and line

### REQ-DERIVED-005: Derived requirements are built
`status: active` | `rev: 1` | `priority: should`

IF an active derived requirement is not named by any `implements` tag in a code
file, THEN speck SHALL report a warning `not-built`.

#### REQ-DERIVED-005.1: No code implements it
- GIVEN an active `DES-STORE-001` and no code tagged `implements: DES-STORE-001`
- WHEN the user runs `speck-check`
- THEN a warning `not-built` names `DES-STORE-001` and the exit code stays 0

### REQ-DERIVED-006: Derived requirements are verified
`status: active` | `rev: 1` | `priority: should`

IF an active derived requirement is not named by any `verifies` tag in a test
file, THEN speck SHALL report a warning `not-verified`.

#### REQ-DERIVED-006.1: No test verifies it
- GIVEN an active `DES-STORE-001` and no test tagged `verifies: DES-STORE-001`
- WHEN the user runs `speck-check`
- THEN a warning `not-verified` names `DES-STORE-001`

#### REQ-DERIVED-006.2: Draft is not counted
- GIVEN `DES-STORE-005` with `status: draft` and no test tagged with it
- WHEN the user runs `speck-check`
- THEN no `not-verified` warning names `DES-STORE-005`

### REQ-DERIVED-007: Replaced, never renumbered
`status: active` | `rev: 1` | `priority: must`

WHEN a derived requirement is replaced by a new one, the old one SHALL keep its
ID with `status: superseded` and a `superseded-by` link to the new one, and speck
SHALL report every link from active items, code or tests to the old one as a
`retired-link` error (REQ-CHECK-003) that names the replacement.

#### REQ-DERIVED-007.1: Code still implements the old rule
- GIVEN `DES-STORE-001` with `status: superseded` | `superseded-by: DES-STORE-003`, and `src/store.py` tagged `implements: DES-STORE-001@2`
- WHEN the user runs `speck-check`
- THEN an error `retired-link` names `src/store.py`, `DES-STORE-001` and `DES-STORE-003`

#### REQ-DERIVED-007.2: Replacement missing
- GIVEN `DES-STORE-001` with `status: superseded` and no `superseded-by`
- WHEN the user runs `speck-check`
- THEN an error `incomplete-supersede` names `DES-STORE-001`

### REQ-DERIVED-008: Shared derived requirements are promotion candidates
`status: active` | `rev: 1` | `priority: should`

WHEN a derived requirement is linked from a spec item outside its own design (a
requirement, another design, or another design's derived requirement), speck
SHALL list an info `promote-candidate` naming it and the item that links to it,
because a rule two designs rely on belongs in the main spec.

#### REQ-DERIVED-008.1: Another design relies on it
- GIVEN `DES-API-002` with `from: REQ-TASK-007` whose text mentions `DES-STORE-001`
- WHEN the user runs `speck-check`
- THEN an info `promote-candidate` names `DES-STORE-001` and `DES-API-002`, and the exit code stays 0

#### REQ-DERIVED-008.2: Links inside its own design
- GIVEN `DES-STORE-002` and the `DES-STORE` index both mention `DES-STORE-001`
- WHEN the user runs `speck-check`
- THEN no `promote-candidate` names `DES-STORE-001`

### REQ-DERIVED-009: Trace and context
`status: active` | `rev: 1` | `priority: should`

WHEN the user runs `speck-trace <design ID>`, speck SHALL list the design's
derived requirements as its children, from every file that defines one; WHEN the
user runs `speck-context <derived ID>`, speck SHALL print the derived
requirement's section and the section of each item it comes from.

#### REQ-DERIVED-009.1: Children across files
- GIVEN `DES-STORE-001` in `store.md` and `DES-STORE-004` in `store/models.md`
- WHEN the user runs `speck-trace DES-STORE`
- THEN both are listed as children of `DES-STORE`

#### REQ-DERIVED-009.2: Context includes the origin
- GIVEN `DES-STORE-001` with `from: REQ-TASK-007`
- WHEN the user runs `speck-context DES-STORE-001`
- THEN the output holds the section of `DES-STORE-001` and the section of `REQ-TASK-007`, each once

### REQ-DERIVED-010: Draft derived requirements wait for the user
`status: active` | `rev: 1` | `priority: should`

WHEN the user runs `speck-inbox`, speck SHALL list every draft derived
requirement with its location, like other drafts (REQ-LOOP-003), and
`speck-accept` SHALL accept it like a draft requirement (REQ-LOOP-004).

The build agent may add and revise active derived requirements without asking,
like the rest of a design (ADR-0008); it writes a draft only when it is unsure.

#### REQ-DERIVED-010.1: Draft in the inbox
- GIVEN `DES-STORE-005` with `status: draft`
- WHEN the user runs `speck-inbox`
- THEN `DES-STORE-005` is listed as a draft with its file and line

#### REQ-DERIVED-010.2: Accept a draft derived requirement
- GIVEN `DES-STORE-005` with `status: draft`
- WHEN the user runs `speck-accept DES-STORE-005`
- THEN its status line reads `status: active` and the rest of the file is unchanged

### REQ-DERIVED-011: New derived requirement with the next free number
`status: active` | `rev: 2` | `priority: should`

WHEN the user runs `speck-new derived <design ID> "<title>"`, speck SHALL append
a heading with the next unused number for that design, written with three digits, counted across every file
that defines one, and a status line with `rev: 1` and an empty `from`, to the
design's own file.

#### REQ-DERIVED-011.1: Number counts every file
- GIVEN `DES-STORE-001` in `store.md` and `DES-STORE-004` in `store/models.md`
- WHEN the user runs `speck-new derived DES-STORE "Writes are atomic"`
- THEN `### DES-STORE-005: Writes are atomic` is appended to `store.md`

#### REQ-DERIVED-011.2: Removed numbers are not reused
- GIVEN `DES-STORE-005` with `status: removed` as the highest number
- WHEN the user runs `speck-new derived DES-STORE "Retry on lock"`
- THEN the new heading is `DES-STORE-006`

### REQ-DERIVED-012: A design is a file, with an optional folder beside it
`status: active` | `rev: 1` | `priority: should`

WHEN the user runs `speck-new design "<title>"`, speck SHALL create the single
file `<slug>.md` in the components folder and no folder; Markdown files in a
folder `<slug>/` beside it SHALL be parsed like any other spec file, so a design
can grow extra files and assets without being renamed (ADR-0010).

#### REQ-DERIVED-012.1: New design is one file
- GIVEN no design named "Store"
- WHEN the user runs `speck-new design "Store"`
- THEN `speck/architecture/components/store.md` is created with front matter `id: DES-STORE`, and no folder `store/`

#### REQ-DERIVED-012.2: Extra file in the folder
- GIVEN `speck/architecture/components/store.md` and `speck/architecture/components/store/models.md` holding `### DES-STORE-004: Task IDs are case-insensitive`
- WHEN the user runs `speck-trace DES-STORE`
- THEN `DES-STORE-004` is listed with the file `store/models.md`
