---
capability: PARSE
title: Parse and index
serves: [GOAL-001]
---
# Parse and index

## Purpose

Read the Markdown docs, code and tests of a repo and turn them into items and
links: the data every other command works on.

## Requirements

### REQ-PARSE-001: Items defined by headings
`status: active` · `rev: 3` · `priority: must`

WHEN a Markdown file under the spec folder contains a heading of the form
`<ID>: <title>`, speck SHALL record an item with that ID, title, file and line.
Only text in one of the shapes of ADR-0019 is an ID: `KIND[-NAME][-NUMBERS]`, with
an upper-case NAME that joins words with `_`, and NUMBERS made of digits and dots.
Text that CommonMark reads as code or HTML (fenced or indented code blocks, HTML
comments) SHALL NOT define items.

#### REQ-PARSE-001.1: Requirement heading
- GIVEN `speck/specs/tasks.md` containing `### REQ-TASK-007: Recurring tasks`
- WHEN the docs are parsed
- THEN an item `REQ-TASK-007` of kind requirement with title "Recurring tasks" is recorded

#### REQ-PARSE-001.2: Scenario belongs to its requirement
- GIVEN `#### REQ-TASK-007.2: Weekdays only` under `REQ-TASK-007`
- WHEN the docs are parsed
- THEN an item `REQ-TASK-007.2` of kind scenario with parent `REQ-TASK-007` is recorded

#### REQ-PARSE-001.3: Commented-out requirement
- GIVEN a spec file with `### REQ-TASK-008: Draft idea` between `<!--` and `-->`
- WHEN the docs are parsed
- THEN no item `REQ-TASK-008` is recorded

#### REQ-PARSE-001.4: One grammar for every kind
- GIVEN a design file with front matter `id: DES-DOMAIN_MODEL` and a heading `### DES-DOMAIN_MODEL-002: IDs are unique`, and a proposal with front matter `id: CHG-LATE_COMPLETION-20261210`
- WHEN the docs are parsed
- THEN items of kind design, derived (parent `DES-DOMAIN_MODEL`) and change are recorded

#### REQ-PARSE-001.5: Old shapes are not IDs
- GIVEN headings `### DES-store.R1: Cache expires` and `### ADR-FOO: Not a decision`
- WHEN the docs are parsed
- THEN no item is recorded for either heading

### REQ-PARSE-002: Item metadata
`status: active` · `rev: 3` · `priority: must`

WHEN the first non-empty line after an item heading holds backticked `key: value`
pairs, or the lines after it are `- key: value` bullets, speck SHALL record them as
the item's fields, reading `status` and `rev` as the item's status and revision.

#### REQ-PARSE-002.1: Status line
- GIVEN a heading followed by `` `status: active` · `rev: 3` ``
- WHEN the docs are parsed
- THEN the item has status `active` and revision 3

#### REQ-PARSE-002.2: Defaults
- GIVEN a requirement heading with no status line
- WHEN the docs are parsed
- THEN the item has status `active` and revision 1

#### REQ-PARSE-002.3: Scenario bullets are not metadata
- GIVEN a scenario whose first bullet is `- GIVEN a task: x`
- WHEN the docs are parsed
- THEN the scenario has no fields

#### REQ-PARSE-002.4: Draft scenario
- GIVEN a scenario heading followed by `` `status: draft` ``
- WHEN the docs are parsed
- THEN the scenario has status `draft`

#### REQ-PARSE-002.5: Any separator between pairs
`status: active`
- GIVEN a heading followed by `` `status: active` | `rev: 3` ``, and another followed by `` `status: active` `rev: 3` ``
- WHEN the docs are parsed
- THEN both items have status `active` and revision 3, because only the backticked pairs count and the text between them is ignored

### REQ-PARSE-003: Items defined by front matter
`status: active` · `rev: 1` · `priority: must`

WHEN a Markdown file starts with YAML front matter that has an `id` key, speck
SHALL record a file-level item with that ID, its status, the first `#` heading as
its title, and one link per ID listed in its link keys.

#### REQ-PARSE-003.1: Design with links
- GIVEN a design file with front matter `id: DES-STORE` and `satisfies: [REQ-TASK-007@2]`
- WHEN the docs are parsed
- THEN item `DES-STORE` exists with a `satisfies` link to `REQ-TASK-007` pinned at revision 2

### REQ-PARSE-004: Tags in code and tests
`status: active` · `rev: 1` · `priority: must`

WHEN a file matched by the configured code or test globs contains a tag
`implements: <IDs>` or `verifies: <IDs>`, speck SHALL record one link per ID with
the file, line and optional pinned revision.

#### REQ-PARSE-004.1: Test tag with pin
- GIVEN `tests/test_store.py` containing `# verifies: REQ-TASK-007.2@3`
- WHEN the repo is parsed
- THEN a `verifies` link from `tests/test_store.py` to `REQ-TASK-007.2` pinned at 3 is recorded

#### REQ-PARSE-004.2: Several IDs in one tag
- GIVEN a docstring line `implements: REQ-A-001@1, DES-STORE`
- WHEN the repo is parsed
- THEN two `implements` links are recorded

### REQ-PARSE-005: Configuration
`status: active` · `rev: 1` · `priority: should`

WHERE a `speck.toml` file exists at the repo root, speck SHALL read the spec folder
and the code and test globs from it; otherwise it SHALL use `speck`, `src/**/*.py`
and `tests/**/*.py`.

#### REQ-PARSE-005.1: Missing config
- GIVEN a repo without `speck.toml`
- WHEN the configuration is loaded
- THEN the spec folder is `speck` and the code globs are `src/**/*.py`

### REQ-PARSE-006: Index export
`status: active` · `rev: 1` · `priority: should`

WHEN the user runs `speck-index`, speck SHALL write every item and link as one JSON
object per line to `.speck/index.jsonl`, rebuilt from scratch each time.

#### REQ-PARSE-006.1: Dry run writes nothing
- GIVEN a parsed repo
- WHEN the user runs `speck-index --dry-run`
- THEN the counts are reported and no file is written

### REQ-PARSE-007: Mentions in prose
`status: active` · `rev: 2` · `priority: should`

WHEN an ID appears in spec prose, speck SHALL record a `mentions` link from the
enclosing item, so a mistyped reference is caught. IDs in code (fenced or
indented blocks, inline code) SHALL be treated as examples, and IDs in HTML
comments as private notes; neither is a mention.

#### REQ-PARSE-007.1: Plain mention
- GIVEN the line "This follows ADR-0002." under `REQ-A-001`
- WHEN the docs are parsed
- THEN a `mentions` link from `REQ-A-001` to `ADR-0002` is recorded

#### REQ-PARSE-007.2: Example in inline code
- GIVEN the line "for example `REQ-TASK-007`"
- WHEN the docs are parsed
- THEN no link to `REQ-TASK-007` is recorded

#### REQ-PARSE-007.3: Note in a comment
- GIVEN the line `<!-- revisit REQ-TASK-009 later -->` under `REQ-A-001`
- WHEN the docs are parsed
- THEN no link to `REQ-TASK-009` is recorded

### REQ-PARSE-008: Product goals
`status: active` · `rev: 1` · `priority: should`

WHEN a spec file contains a heading `GOAL-<NNN>: <title>`, speck SHALL record a
goal item; WHEN a requirement's metadata or a capability file's front matter has
`serves: <GOAL IDs>`, speck SHALL record a `serves` link to each goal.

#### REQ-PARSE-008.1: Goal in the vision
- GIVEN `speck/product/vision.md` containing `### GOAL-001: Specs live in the repo`
- WHEN the docs are parsed
- THEN an item `GOAL-001` of kind goal is recorded

#### REQ-PARSE-008.2: Capability serves a goal
- GIVEN `speck/specs/tasks.md` with front matter `serves: [GOAL-001]`
- WHEN the docs are parsed
- THEN a `serves` link from `speck/specs/tasks.md` to `GOAL-001` is recorded

### REQ-PARSE-009: Format version
`status: active` · `rev: 1` · `priority: must`

speck SHALL read the repo's format version from `format` in the `[speck]` table of
`speck.toml`, as `<major>.<minor>`; WHERE the key or the file is missing, it SHALL
take the format to be `0.1`. `speck-init` SHALL write the format speck reads.

#### REQ-PARSE-009.1: Format from speck.toml
- GIVEN `speck.toml` with `format = "0.2"` in `[speck]`
- WHEN the configuration is loaded
- THEN the format is `0.2`

#### REQ-PARSE-009.2: No format means 0.1
- GIVEN a repo without `speck.toml`
- WHEN the configuration is loaded
- THEN the format is `0.1`

#### REQ-PARSE-009.3: A new repo gets the current format
- GIVEN an empty folder
- WHEN the user runs `speck-init`
- THEN `speck.toml` holds the format speck reads

### REQ-PARSE-010: Tags in user docs
`status: active` · `rev: 1` · `priority: should`

WHEN a file matched by the docs globs contains a tag `documents: <IDs>`, speck SHALL
record one `documents` link per ID with the file, line and optional pinned
revision. The docs globs come from `docs` in the `[speck]` table of `speck.toml`;
WHERE the key is missing, they SHALL be `docs/**/*.md`. speck SHALL read only
`documents:` tags in these files, and SHALL NOT read files in the spec folder as
docs.

#### REQ-PARSE-010.1: Doc page with a pin
- GIVEN `docs/check.md` containing `<!-- documents: REQ-CHECK-008@1 -->`
- WHEN the repo is parsed
- THEN a `documents` link from `docs/check.md` to `REQ-CHECK-008` pinned at 1 is recorded

#### REQ-PARSE-010.2: Other tags in docs are not read
- GIVEN `docs/check.md` containing a line `implements: REQ-CHECK-008@1`
- WHEN the repo is parsed
- THEN no link is recorded from `docs/check.md`

#### REQ-PARSE-010.3: Docs globs from speck.toml
- GIVEN `speck.toml` with `docs = ["manual/**/*.md"]` in `[speck]`
- WHEN the configuration is loaded
- THEN the docs globs are `manual/**/*.md`
