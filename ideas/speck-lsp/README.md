# speck-lsp: spec IDs as live links in the editor

- Status: exploring
- Started: 2026-12-12
- Question: can a small language server make every spec ID in any file (spec,
  code, comments, tests) hoverable, jumpable and checked in the editor?
- Decides it: a prototype with hover and go-to-definition used for a week on this
  repo, in the user's editor.

## Why it is feasible

- IDs have a fixed shape (`ID_PATTERN` in `model.py`), so finding the ID under the
  cursor is a regex on one line, in any file type. No language parsing needed.
- The model already exists: `build_repo` gives items with their source
  (path:line), links, and `speck-check` findings with path:line.
- Grep already works: in `src` and `tests` there are 1145 ID mentions, 554 on
  `implements:`/`verifies:` lines and about 590 in plain comments. `grep -rn` of
  one ID across the repo takes about 10 ms.

## Features, by value

1. Hover: title, status, rev and text of the ID under the cursor.
2. Go to definition: jump to the heading that defines the ID.
3. Diagnostics: `speck-check` findings (stale pins, dangling links) shown in place.
4. Find references: every place that names the ID.
5. Completion: `REQ-` offers IDs; `@` offers the current rev.
6. Code action: bump a stale pin to the current rev.
7. Outline: items of a spec file as document symbols.

## Weak links (IDs in plain comments)

- Hover and definition work on them unchanged: the cursor only needs an ID.
- References and diagnostics do not: the model reads only tag lines, so the
  ~590 comment mentions are invisible to it. Fix: also index every ID mention in
  code as a `mentions` link (the spec side already does this, REQ-PARSE-007).
  Then a stale `@rev` in a comment can be reported too.

## Is the ID format unique enough? (tested 2026-12-12)

Ran `ID_PATTERN` over this repo and over `.venv/lib` (934 files of third-party
code), and checked each match against the IDs the spec defines:

- Third-party code: no false matches; the only hits were speck's own examples.
- This repo: every match that is not a real ID is a made-up example (`REQ-TASK-007`,
  `DES-store.R1`, `REQ-A-001`) in tests, skills and spec text.
- So: match the pattern, then keep only IDs the spec defines. Weakest shape is
  `DES-<slug>` (lowercase, could meet words such as cipher names); the known-ID
  filter covers it.
- Update after ADR-0019 (merged in PR #22): every ID is now uppercase
  `KIND[-NAME][-NUMBERS][@VERSION]`, so the lowercase `DES-<slug>` shape and
  `.Rn` rules are gone. The test above ran on the old shapes; rerun it before
  building.

Decisions this leaves for references:

- Does a requirement's references include its scenarios (`REQ-X-001.2`) and
  pinned forms (`REQ-X-001@3`)? Leaning: yes, grouped.
- Count IDs inside Markdown code blocks? The spec parser ignores them (REQ-PARSE-007).
- Scope: files from `git ls-files`, so `.venv`, build output and ignored files drop out.
- Bonus: LSP `documentHighlight` marks every occurrence of the ID in the open file
  when the cursor is on it.

## Shape

- `speck-lsp`, an interface-layer command over the existing library.
- Library: pygls (Python LSP framework, the usual choice). A new dependency, so an
  ADR is needed (principle 6).
- Rebuild the repo on save; 300 items parse fast. Incremental per file only if slow.
- Runs beside the language's own server (pyright and speck-lsp on one `.py`
  file); VS Code, Neovim, Helix and Zed all support several servers per file.

## Open questions

- Which editor first? VS Code needs a small extension package; Neovim, Helix and
  Zed need only config.
- Index comment mentions as `mentions` links: a spec change (REQ-PARSE-004), and
  should mentions in code be checked for stale pins?
- Hover content: the item text only, or also its links (what `speck-context` prints)?
- Is an MCP server for agents a separate thing, or can agents use the CLI as today?
- References:
  [pygls](https://github.com/openlawlibrary/pygls),
  [pygls hover example](https://github.com/openlawlibrary/pygls/blob/main/docs/source/servers/examples/hover.rst),
  [LSP specification](https://microsoft.github.io/language-server-protocol/).
