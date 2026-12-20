---
capability: CHECK
title: Integrity check
serves: [GOAL-002]
---
# Integrity check

## Purpose

Prove that requirements, designs, decisions, tests and code still agree, and say
exactly where they do not.

## Requirements

### REQ-CHECK-001: Unique IDs
`status: active` · `rev: 1` · `priority: must`

IF the same ID is defined more than once, THEN speck SHALL report an error naming
every location.

#### REQ-CHECK-001.1: Duplicate requirement
- GIVEN `REQ-TASK-001` defined in two spec files
- WHEN the user runs `speck-check`
- THEN an error `duplicate-id` lists both files and the exit code is 1

### REQ-CHECK-002: No dangling links
`status: active` · `rev: 1` · `priority: must`

IF a link points at an ID that is not defined, THEN speck SHALL report an error
with the file and line of the link.

#### REQ-CHECK-002.1: Typo in a test tag
- GIVEN a test tagged `verifies: REQ-TASK-070.1` and no such scenario
- WHEN the user runs `speck-check`
- THEN an error `dangling-link` names the test file and line

### REQ-CHECK-003: No links to retired items
`status: active` · `rev: 1` · `priority: must`

IF a link from an active item, code or test points at an item whose status is
`removed`, `superseded` or `rejected`, THEN speck SHALL report an error.

#### REQ-CHECK-003.1: Code implements a removed requirement
- GIVEN `REQ-TASK-002` with `status: removed` and code tagged `implements: REQ-TASK-002`
- WHEN the user runs `speck-check`
- THEN an error `retired-link` is reported

### REQ-CHECK-004: Requirements have scenarios
`status: active` · `rev: 1` · `priority: must`

IF an active requirement has no scenario, THEN speck SHALL report an error.

#### REQ-CHECK-004.1: Bare requirement
- GIVEN an active requirement with no `####` scenario under it
- WHEN the user runs `speck-check`
- THEN an error `no-scenario` is reported

### REQ-CHECK-005: Requirements are designed
`status: active` · `rev: 1` · `priority: should`

IF an active requirement is not named by any active design's `satisfies` list,
THEN speck SHALL report a warning.

#### REQ-CHECK-005.1: Undesigned requirement
- GIVEN an active requirement and no design that satisfies it
- WHEN the user runs `speck-check`
- THEN a warning `not-designed` is reported and the exit code stays 0

### REQ-CHECK-006: Scenarios are verified
`status: active` · `rev: 2` · `priority: should`

IF an active requirement's scenario that is not a draft is not named by any
`verifies` tag in a test file, THEN speck SHALL report a warning.

#### REQ-CHECK-006.1: Untested scenario
- GIVEN scenario `REQ-TASK-007.2` and no test tagged with it
- WHEN the user runs `speck-check`
- THEN a warning `not-verified` is reported

#### REQ-CHECK-006.2: Draft scenario
- GIVEN scenario `REQ-TASK-007.3` with `status: draft` and no test tagged with it
- WHEN the user runs `speck-check`
- THEN no `not-verified` warning names it

### REQ-CHECK-007: Complete decisions
`status: active` · `rev: 1` · `priority: must`

IF an ADR has status `accepted` and lacks a `Decision` or `Confirmation` section, or
has status `superseded` without a valid `superseded-by`, THEN speck SHALL report
an error.

#### REQ-CHECK-007.1: Accepted without confirmation
- GIVEN `ADR-0003` with `status: accepted` and no `## Confirmation` section
- WHEN the user runs `speck-check`
- THEN an error `incomplete-decision` is reported

### REQ-CHECK-008: Stale pins
`status: active` · `rev: 1` · `priority: must`

IF a link is pinned to a revision lower than its target's current revision, THEN
speck SHALL report an error naming the link and both revisions.

#### REQ-CHECK-008.1: Requirement revised
- GIVEN `REQ-TASK-007` at `rev: 4` and a design with `satisfies: [REQ-TASK-007@3]`
- WHEN the user runs `speck-check`
- THEN an error `stale-pin` reports revision 3 against current revision 4

#### REQ-CHECK-008.2: Scenario inherits its requirement's revision
- GIVEN `REQ-TASK-007` at `rev: 4` and a test tagged `verifies: REQ-TASK-007.2@3`
- WHEN the user runs `speck-check`
- THEN an error `stale-pin` is reported

### REQ-CHECK-009: Open items
`status: active` · `rev: 2` · `priority: should`

WHEN the docs contain `[NEEDS CLARIFICATION: ...]` markers, ADRs with status
`open`, or test cases with `covers: none`, speck SHALL list each as info. A test
case with `covers: test-only` checks an implementation detail on purpose and
SHALL NOT be listed.

#### REQ-CHECK-009.1: Clarification marker
- GIVEN a spec line `[NEEDS CLARIFICATION: does lateness shift the series?]`
- WHEN the user runs `speck-check`
- THEN an info `needs-clarification` is listed and the exit code stays 0

#### REQ-CHECK-009.2: Test-only case
- GIVEN test cases `TP-0001.1` with `covers: none` and `TP-0001.2` with `covers: test-only`
- WHEN the user runs `speck-check`
- THEN a `spec-gap` info names `TP-0001.1` and none names `TP-0001.2`

### REQ-CHECK-010: Untraced code
`status: active` · `rev: 1` · `priority: should`

IF a file matched by the code globs contains no `implements` tag, THEN speck SHALL
report a warning, so every module stays tied to the spec.

#### REQ-CHECK-010.1: Module without a tag
- GIVEN `src/app/util.py` with no `implements:` tag
- WHEN the user runs `speck-check`
- THEN a warning `untraced-code` names the file

### REQ-CHECK-012: Wrapped tags
`status: active` · `rev: 1` · `priority: should`

IF a line in a file matched by the code or test globs directly follows an
`implements:` or `verifies:` tag and holds nothing but IDs, THEN speck SHALL report
a warning `wrapped-tag` naming that line, because speck reads only the tag's own
line (REQ-PARSE-004) and the IDs on it would be lost.

#### REQ-CHECK-012.1: IDs wrapped onto the next line
- GIVEN `src/app/store.py` with a docstring line `implements: REQ-A-001@1,` followed by `REQ-A-002@1`
- WHEN the user runs `speck-check`
- THEN a warning `wrapped-tag` names `src/app/store.py` and the line holding `REQ-A-002@1`

#### REQ-CHECK-012.2: Prose after a tag
- GIVEN `src/app/store.py` with `implements: REQ-A-001@1` followed by the line `Stores tasks (see REQ-A-002).`
- WHEN the user runs `speck-check`
- THEN no `wrapped-tag` warning is reported

### REQ-CHECK-013: Long tags
`status: active` · `rev: 1` · `priority: should`

WHERE `speck.toml` sets `tag_line_length` in its `[speck]` table, IF an
`implements:` or `verifies:` tag line in a file matched by the code or test globs is
longer than that many characters and names more than one ID, THEN speck SHALL report
a warning `long-tag` naming that line, so the tag can be split by repeating it on a
new line.

#### REQ-CHECK-013.1: Long tag with several IDs
- GIVEN `speck.toml` with `tag_line_length = 40` and `src/app/store.py` with the line `implements: REQ-A-001@1, REQ-A-002@1, REQ-A-003@1`
- WHEN the user runs `speck-check`
- THEN a warning `long-tag` names `src/app/store.py` and that line

#### REQ-CHECK-013.2: One ID cannot be split
- GIVEN `speck.toml` with `tag_line_length = 20` and `src/app/store.py` with the line `implements: REQ-A-001@1`
- WHEN the user runs `speck-check`
- THEN no `long-tag` warning is reported

#### REQ-CHECK-013.3: No limit set
- GIVEN `speck.toml` without `tag_line_length` and a tag line of 300 characters
- WHEN the user runs `speck-check`
- THEN no `long-tag` warning is reported

### REQ-CHECK-014: Format mismatch
`status: active` · `rev: 1` · `priority: must`

IF the repo's format version (REQ-PARSE-009) is not the one speck reads, THEN
`speck-check` SHALL report one error and no other findings: `format-outdated`
naming both versions and the `speck-migrate` skill when the repo is older, or
`format-newer` asking for a newer speck when the repo is newer.

#### REQ-CHECK-014.1: Older repo
- GIVEN a repo without `format` in `speck.toml` and a design `DES-store` with rule `DES-store.R1`
- WHEN the user runs `speck-check`
- THEN the only finding is the error `format-outdated`, naming `0.1`, the current format and `speck-migrate`

#### REQ-CHECK-014.2: Newer repo
- GIVEN `speck.toml` with `format = "9.0"`
- WHEN the user runs `speck-check`
- THEN the only finding is the error `format-newer`

#### REQ-CHECK-014.3: Versions compare as numbers
- GIVEN speck reads format `0.2` and `speck.toml` has `format = "0.10"`
- WHEN the user runs `speck-check`
- THEN the error is `format-newer`, not `format-outdated`

### REQ-CHECK-015: Stale docs
`status: active` · `rev: 1` · `priority: should`

IF a `documents` link (REQ-PARSE-010) is pinned to a revision other than its
target's current revision, THEN speck SHALL report a warning `stale-doc` naming
the doc file, the line and both revisions, and SHALL NOT report `stale-pin` for
that link.

#### REQ-CHECK-015.1: Requirement revised after the doc was written
- GIVEN `REQ-TASK-007` at `rev: 4` and `docs/tasks.md` containing `<!-- documents: REQ-TASK-007@3 -->`
- WHEN the user runs `speck-check`
- THEN a warning `stale-doc` names `docs/tasks.md`, revision 3 and revision 4, and no `stale-pin` error is reported

#### REQ-CHECK-015.2: Doc up to date
- GIVEN `REQ-TASK-007` at `rev: 4` and `docs/tasks.md` containing `<!-- documents: REQ-TASK-007@4 -->`
- WHEN the user runs `speck-check`
- THEN no `stale-doc` warning is reported

### REQ-CHECK-016: Unsorted IDs
`status: active` · `rev: 1` · `priority: should`

IF the IDs of an `implements:`, `verifies:` or `documents:` tag, or of a link list in
front matter (`satisfies`, `decisions`, `affects`, `adds`, `modifies`, `removes`,
`covers`, `from`, `superseded-by`, `serves`), or of such a link on a status line or
field bullet under a defining heading, are not in ID order or hold the same
reference twice, OR a tag that spans several lines holds more than one kind on one
line, THEN speck SHALL report a warning `unsorted-ids` naming the file and the first
line. ID order is by kind (GOAL, REQ, DES, ADR, TP, CONV, QUAL, CHG), then by NAME,
then by NUMBERS compared as numbers, then by pin. A tag spans several lines when the
same tag, with the same text before and after the IDs, is on consecutive lines. A
tag line that holds anything other than IDs, commas and a closing `-->` is not
judged.

#### REQ-CHECK-016.1: Tag out of order
- GIVEN `src/app/store.py` with the line `implements: REQ-A-002@1, REQ-A-001@1`
- WHEN the user runs `speck-check`
- THEN a warning `unsorted-ids` names `src/app/store.py` and that line

#### REQ-CHECK-016.2: Numbers compare as numbers
- GIVEN `src/app/store.py` with the line `implements: DES-STORE, REQ-A-002@1, REQ-A-010@1`
- WHEN the user runs `speck-check`
- THEN no `unsorted-ids` warning is reported

#### REQ-CHECK-016.3: Kinds mixed in a tag of several lines
- GIVEN `src/app/store.py` with the lines `implements: REQ-A-001@1, DES-STORE` and `implements: ADR-0001`
- WHEN the user runs `speck-check`
- THEN a warning `unsorted-ids` names the first of those lines

#### REQ-CHECK-016.4: Front matter list out of order
- GIVEN a design with front matter `satisfies: [REQ-A-002@1, REQ-A-001@1]`
- WHEN the user runs `speck-check`
- THEN a warning `unsorted-ids` names the design file and the `satisfies` line

#### REQ-CHECK-016.5: The same reference twice
- GIVEN `tests/test_store.py` with the line `# verifies: REQ-A-001.1@1, REQ-A-001.1@1`
- WHEN the user runs `speck-check`
- THEN a warning `unsorted-ids` is reported

#### REQ-CHECK-016.6: Status line out of order
- GIVEN a convention whose status line is `` `status: active` · `from: ADR-0012, ADR-0002` ``
- WHEN the user runs `speck-check`
- THEN a warning `unsorted-ids` names the status line

### REQ-CHECK-011: Exit status
`status: active` · `rev: 1` · `priority: must`

WHEN `speck-check` finishes, speck SHALL exit 1 if any error was found, or if any
warning was found and `--strict` was given; otherwise it SHALL exit 0.

#### REQ-CHECK-011.1: Strict mode
- GIVEN a repo with one warning and no errors
- WHEN the user runs `speck-check --strict`
- THEN the exit code is 1

### REQ-CHECK-017: Requirements are built
`status: active` · `rev: 1` · `priority: should`

IF an active requirement is not named by any `implements` tag in a code file, itself
or through one of its scenarios, THEN speck SHALL report a warning `not-built`, so a
forgotten tag shows without asking every helper function for one.

#### REQ-CHECK-017.1: No code names it
- GIVEN an active `REQ-TASK-007` and no code tagged with it
- WHEN the user runs `speck-check`
- THEN a warning `not-built` names `REQ-TASK-007` and the exit code stays 0

#### REQ-CHECK-017.2: Code names a scenario
- GIVEN `src/app/store.py` tagged `implements: REQ-TASK-007.1@4`
- WHEN the user runs `speck-check`
- THEN no `not-built` warning names `REQ-TASK-007`

#### REQ-CHECK-017.3: Only a test file names it
- GIVEN `tests/test_store.py` tagged `implements: REQ-TASK-007@4` and no code tagged with it
- WHEN the user runs `speck-check`
- THEN a warning `not-built` names `REQ-TASK-007`

#### REQ-CHECK-017.4: Draft requirement
- GIVEN `REQ-TASK-008` with `status: draft` and no code tagged with it
- WHEN the user runs `speck-check`
- THEN no `not-built` warning names `REQ-TASK-008`
