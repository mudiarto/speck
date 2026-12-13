---
id: CHG-DOCS_AS_CODE-20261212
status: done         # draft | approved | in-progress | done | dropped
adds: [REQ-CHANGE-008, REQ-CHECK-015, REQ-PARSE-010, CONV-DOC-001, CONV-DOC-002]
modifies: []
removes: []
decisions: []
---
# Docs as code

## Why

speck has no user guide. The README mixes the pitch, install steps and reference
tables, and nothing tells an agent to update it when a command or the format
changes, so it drifts. The user wants a guide in `docs/` in simple technical
English, and wants the docs treated like code: each page points at the spec it
explains, so a spec change also shows which pages to update.

## What changes

- New `docs/` guide: why speck, install, IDs, commands, skills and agents, a
  change from start to end, format versions. The README keeps a short intro, a
  quick install and links into `docs/`.
- Doc pages carry `documents: <IDs>` tags. `speck.toml` gains `docs` (default
  `docs/**/*.md`).
- `speck-check` warns `stale-doc` when a doc pins an old revision; `speck-impact`
  lists doc pages after tests.
- CONV-DOC-001 (pin the spec, update docs in the same change) and CONV-DOC-002
  (simplified technical English); AGENTS.md, the init template and the
  speck-change skill point at them.

## Out of scope

- Doc pages in the graph and the picker (`speck-graph`, `speck-browse`).
- A rule that every requirement has a doc page; not every promise needs a guide.
- Reading `documents:` tags in code files.

## Risks and open questions

- Not a format bump (CONV-CODE-007): existing repos read the same, unless a file
  under `docs/` already holds a line with `documents:` followed by an ID.
