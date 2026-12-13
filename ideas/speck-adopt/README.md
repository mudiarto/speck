# speck-adopt: a spec for code that already exists

- Status: parked (2026-12-12: not needed for the current project)
- Started: 2026-11-30
- Question: can speck infer a spec from an existing codebase (code, docs, tests,
  git history), so a person can understand it, for example an open source project?
- Decides it: the experiment below. Stop if more than about 10% of sampled claims
  are false.

## Goal

Understanding, not taking over the code. So no build loop, no accept gates and no
full verification; evidence is the trust signal instead.

## Current direction

- **No tags in the code.** A map links code to the spec; its format is decided in
  [speck-map](../speck-map/README.md) (JSONL, one file per source file, one row per
  symbol and ID). Code stays untouched, so upstream rebases do not conflict.
- **Spec lives beside the code on a branch that only adds files** (`speck/`,
  `speck.toml`, the map). A jj mega merge is needed only if we also carry patches.
- **One command, `speck-adopt`, on the same data model**, with subcommands
  `map`, `stale`, `at FILE:LINE` and `rename TABLE`. This needs an ADR, because
  ADR-0002 chose one thin command per job. LLM work goes in a skill.
- **Draft IDs, renumber later.** Safe while no code carries tags: rename in one pass
  from an old-to-new table, carrying scenarios along. Freeze IDs once relied on.
- **New status `inferred`**, so the check rules (which act on `active`) and the
  inbox (which lists `draft`) skip inferred items. Not tested yet.
- **Evidence per claim:** `documented`, `tested`, `commit` or `code-only`. No reason
  (why) without a cited doc or commit; otherwise `[NEEDS CLARIFICATION]`.

## Pipeline sketch

1. Map (no LLM): symbols, call graph, tests, git history.
2. Outline (strong model): goals, glossary, capabilities from docs. Human reviews it.
3. Extract (local model): small claims per symbol cluster, with evidence.
4. Verify (local model, fresh context): try to refute each claim; run a test if possible.
5. Merge (strong model): deduplicate, assign IDs, write drafts and map rows.
6. Update: changed symbols since the last commit, redo 3 to 5 for those only.

## Risks

- Circular spec: code-derived claims make bugs into requirements.
- Invented reasons for ADRs and goals.
- Wrong level of detail (one requirement per function).
- Hashes miss behaviour changes in callees; renamed symbols need rematching.
- Untrusted repo text (prompt injection) and running its tests: sandbox, no network.
- Scope: the vision targets apps you build spec-first; this needs a new goal.

## Existing tools

No tool found both maps code per commit and keeps our own data on symbols. So use
a tool for the map and keep speck data in our Markdown map, joined by qualified name.

- codebase-memory-mcp (installed): symbols with qualified name and line range,
  CALLS, IMPORTS, TESTS edges; `detect_changes` maps a git diff to changed symbols
  and their callers. No custom data on nodes. Unchecked: whether qualified names
  stay stable across re-indexes, indexing an old commit, calling it from a script.
- [GitCortex](https://docs.rs/gitcortex/0.7.3/gcx/): re-indexes on each commit via
  git hooks, graph per branch, MCP server. Not tried.
- [symgraph](https://docs.rs/crate/symgraph/latest/source/src/lib.rs): tree-sitter
  plus SQLite, incremental. Not tried.
- [Glean](https://glean.software), [Kythe](https://kythe.io): accept custom facts,
  heavy to run. [Swimm](https://swimm.io): links docs to code, commercial.
- Baseline to beat: [DeepWiki](https://deepwiki.com).

## Next step

Experiment on a stripped copy of speck (no `speck/`, changes, tags, git history or
docs that quote the spec): hand-write one map file for `parse.py`, let a local model
extract claims, and compare them with the real `REQ-PARSE-*`.

## Open questions

- Where does the spec live: a branch in the upstream repo that only adds files, or
  the private overlay from [speck-clean](../speck-clean/README.md)?
- Command layout: `speck-adopt` with subcommands departs from ADR-0002 (one thin
  command per job). Write an ADR, or split into separate commands?
- Does a new `inferred` status really skip the check rules and the inbox? Not tested.
- Renumbering: derived requirements are "never renumbered" (REQ-DERIVED-007). Write
  an exception for inferred specs? When are IDs frozen?
- Grouping: use temporary claim keys until capabilities are settled, then assign IDs?
- Level of detail: what becomes a `REQ-*` (public behaviour) and what a `DES-*`
  (internals)?
- Which local model and agent CLI run steps 3 and 4? How is the 10% false-claim
  rate measured (sample size, who judges)?
- Experiment: how to strip the speck copy so nothing leaks the answer (git
  history, docs that quote the spec, skills)?
- Sandbox for reading untrusted repos and running their tests: what tool?
- Vision: add a goal for understanding code you did not write, or keep adopt
  outside speck's scope?

## Side findings

- `parse_source` reads only the line holding `implements:`, so IDs on a
  continuation line are not linked (for example `REQ-LOOP-012@2` in the module
  docstring of `src/speck/config.py`).
