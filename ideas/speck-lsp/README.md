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
