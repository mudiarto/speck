# speck-map: from a piece of code to the spec behind it

- Status: parked (2026-12-12: not needed for the current project)
- Started: 2026-12-02
- Question: can speck keep a committed, text-based map from code symbols to spec
  IDs, kept current from git history, that people and agents can query?
- Decides it: a working `at FILE:LINE` lookup on speck itself and on one adopted
  repo, with rows that survive a few upstream commits without manual fixing.
- Related: [speck-adopt](../speck-adopt/README.md) fills a map;
  [speck-clean](../speck-clean/README.md) relies on one.

## Idea

- **A map row is just another source of `Link`s.** Code tags (`implements:`,
  `verifies:`) already become `Link` objects in `parse_source`. A map file is a
  second source of the same links. Owned repos: tags in code, map derivable from
  them. Adopted repos: the map is the only source.
- **Anchor = qualified symbol name + content hash**, plus the commit it was checked
  at. Lines are looked up at that commit, never stored as truth.
- **The hash ignores speck comments**, or adding or removing tags would make every
  row stale (and break speck-clean).

## Maintenance from git

Per new commit, for each row:

- hash unchanged: update its line range silently;
- hash changed: mark stale;
- symbol gone: try git rename detection (`git diff -M`), then a symbol with the same
  hash elsewhere, then ask.

Callers of a changed symbol may change behaviour too; codebase-memory-mcp's
`detect_changes` can list them.

## "Which spec caused this code?"

1. The map row (main route).
2. `git blame` then commit then change ID. Fallback only: just 7 of speck's last 33
   commit subjects name an ID. It becomes useful only if commits must name their
   change.

## Storage

- Source of truth: JSONL, committed (decided 2026-12-02: the map is for machines,
  not people). It departs from principle 1, so it needs an ADR before code.
- Fast search: a rebuildable cache, like `.speck/index.jsonl` (REQ-PARSE-006).
  SQLite (`sqlite3`, standard library, no new dependency) only once search is
  measurably slow.

## Interfaces

- People: an `at FILE:LINE` view in `speck-browse`.
- Agents: `speck-map at FILE:LINE --json`; an MCP server as a thin wrapper over the
  CLI, so the logic lives in one place.

## Filling the map automatically: two kinds of row

- **Provenance (automatic, complete):** "this code was last changed while working
  on REQ-X". speck-loop already knows the current work item, so after a task passes
  verify it can diff the task's commit and write a row for each changed symbol, with
  no help from the agent. Combined with blame, every line gets one.
  Noise: refactors and helper fixes done during a task get the task's ID.
- **Meaning (judged, partial):** "this code implements REQ-X". Needs a person or a
  model to confirm. Provenance rows are the candidates it starts from.

Keep them as two relations (`changed-for` and `implements`), so a guess never
looks like a fact.

## Row shape (draft)

```json
{"symbol": "src/speck/parse.py::parse_source", "kind": "function",
 "hash": "9f31c2", "commit": "cec8b82",
 "relation": "implements", "id": "REQ-PARSE-004", "rev": 1,
 "by": "inferred", "evidence": ["code", "test"], "status": "current"}
```

- One row per (symbol, ID) pair (decided 2026-12-02): a function that implements
  three requirements has three lines, so updates and diffs touch one line each.
- `symbol` is a plain path, `<file>::<qualified name>` (decided 2026-12-02), not a
  SCIP symbol, which exists only where the repo builds. Tie-breaker: when a symbol
  disappears and a new one has the same hash, it is the same code moved or renamed,
  so the row is updated, not re-inferred.
- `relation`: `implements`, `verifies` or `changed-for`.
- `by`: `task` (automatic, from your own work), `inferred` (model) or `user`
  (confirmed by you).
- `status`: `current` or `stale`. A stale row keeps its ID until re-inferred, so
  lookups still answer, with a warning.
- The hash covers the symbol's text with comments and whitespace removed
  (decided 2026-12-02), so doc-only edits trigger no re-inference. Cost: a comment
  fix that changes meaning goes unnoticed.

## File layout

One JSONL file per source file, mirroring its path, such as
`map/src/speck/parse.py.jsonl` (decided 2026-12-02). Updates are driven by code
changes, so an upstream change to one source file touches one map file, and a
moved source file moves one map file.

## Granularity: one row per function, not per line

- Rows are per function (symbol). A line lookup finds the function that encloses
  the line at query time; nothing is stored per line, and blame output is not stored.
- Code that is not a function (top-level code, config, SQL, templates, generated
  code, closures, very large functions) gets a class, file or line-range row.

## Code you did not write (brownfield)

Hooks only see your own work. Upstream commits arrive with no task attached, so:

1. On pull: diff old upstream against new, find functions whose hash changed.
2. Mark their rows stale.
3. Re-infer only those in a background batch (decided 2026-12-02), so a pull stays
   fast and the cost lands on the idle local model. Use the function's history as evidence
   (`git log -L :<function>:<file>` lists the commits that touched one function;
   their messages often name a PR or issue).

| Who wrote it | How the row is made | Trust |
| --- | --- | --- |
| You, through speck | Automatically from the current task | Provenance high, meaning needs a check |
| Upstream, anyone | Stale on pull, then re-inferred | Inferred, with evidence |

## Analyzer: what gives us symbols and references

Three layers, cheapest first:

- **tree-sitter:** syntax only. Symbols and line ranges, no build setup needed.
  Enough for anchors and hashes.
- **SCIP indexers** (scip-python, scip-typescript, scip-java, ...): one batch run
  per commit, writes definitions and references with global symbol strings
  (scheme, package, descriptors). Batch per commit fits a map better than a live
  server, and the symbol strings may answer "are names stable?".
- **LSP via a client library** such as multilspy (Microsoft, Python): starts real
  language servers and asks them (definitions, references, call hierarchy).
  Most precise, but slow to start and needs the project's dependencies installed.

Also already installed: codebase-memory-mcp (symbols, calls, `detect_changes`).
Every layer except tree-sitter needs the target repo to build, which adopted
repos often do not do easily.

## Open questions

- Tie-breaker for identical code: apply it only when exactly one new symbol has the
  hash (small identical functions, such as getters, share one), else mark stale?
- Which analyzer first? Leaning: tree-sitter for symbols and ranges, SCIP for
  references only where the repo builds.
- Qualified names: how are nested functions, overloads, closures and anonymous
  functions named?
- Code that is not a function: exact row format for class, file and line-range rows.
- Hash normalization: removing comments needs a parser per language (tree-sitter?).
- Should a change to a function also mark its callers stale (codebase-memory-mcp
  `detect_changes` lists them), or only the function itself?
- Background re-inference: what runs it (speck-loop, cron, a queue), and how does a
  lookup present a stale row?
- ADR for JSONL as a source, against principle 1.
- Where the map folder lives: in the repo, or in the overlay (speck-clean)?
- Parser: how map rows become `Link`s next to code tags. In owned repos, is the
  map derived from tags, or do both exist?
- Fast search: when does SQLite earn its place, and what does it index?
- Interfaces: `at FILE:LINE` in `speck-browse`, a `--json` CLI, an MCP wrapper.
  Which first?
- Does `git log -L :<function>:<file>` find functions in the languages we care about?
- References:
  [multilspy](https://pypi.org/project/multilspy/),
  [SCIP](https://github.com/sourcegraph/scip),
  [SCIP symbol format (Rust crate)](https://docs.rs/crate/scip/0.8.0/source/src/symbol.rs).
