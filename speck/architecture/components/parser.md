---
id: DES-PARSER
status: active
satisfies: [REQ-CHECK-012@1, REQ-CHECK-013@1, REQ-CHECK-016@1, REQ-DERIVED-001@2, REQ-DERIVED-002@1, REQ-DERIVED-012@1, REQ-PARSE-001@3, REQ-PARSE-002@3, REQ-PARSE-003@1, REQ-PARSE-004@1, REQ-PARSE-007@2, REQ-PARSE-008@1, REQ-PARSE-010@1, QUAL-004@1]
decisions: [ADR-0001, ADR-0002, ADR-0005]
code: [src/speck/parse.py]
---
# Parser

## Responsibility

Turns files into `Item`, `Link` and `Marker` records and assembles the `Repo`.
Never judges: problems are found by DES-RULES.

## Interface

- `parse_front_matter(text) -> (fields, body, body_start_line)`: a small YAML subset:
  `key: value`, `key: [a, b]`, block lists, `#` comments.
- `parse_markdown(path, text) -> ParsedFile`: items from front matter and headings,
  links from front matter, status lines, `- key: value` bullets, mentions in prose,
  and `[NEEDS CLARIFICATION: ...]` markers. Code and HTML are skipped.
- `read_markdown(text) -> MarkdownStructure`: headings (line, level, text) and
  the prose of each line with code and HTML removed. `parse_markdown` and
  `queries.section_text` both use it, so they agree on where a section ends.
- `parse_source(path, text, tag) -> list[Link]`: `implements:` and
  `verifies:` tags in code and tests; with `_DOC_TAG`, `documents:` tags in user
  docs. `build_repo` reads `Config.doc_globs` into `Repo.doc_files`, skipping
  files under the spec folder and code or test files, and reads only
  `documents:` there (REQ-PARSE-010).
- `find_wrapped_tags(path, text) -> list[Source]`: lines right after a tag that
  hold only IDs; `build_repo` keeps them in `Repo.wrapped_tags` for the
  `wrapped-tag` rule (REQ-CHECK-012). Not markers: a marker is a question that
  blocks work, and this is a typo to fix.
- `find_long_tags(path, text, limit) -> list[Source]`: tag lines longer than
  `limit` that name more than one ID; `build_repo` keeps them in `Repo.long_tags`
  for the `long-tag` rule, only when `Config.tag_line_length` is set (REQ-CHECK-013).
- `tag_blocks`, `front_matter_lists`, `is_unsorted` and `find_unsorted_ids`: judge ID
  order for the `unsorted-ids` rule; `build_repo` fills `Repo.unsorted_ids` from code,
  test, doc and spec files (REQ-CHECK-016; rewriting is DES-FORMATTER).
- `build_repo(root, config) -> Repo`.

## Behaviour

1. Front matter `id` defines a file-level item; the first `#` heading is its title.
2. A heading `#{2,6} <ID>: <title>` defines an item. Its metadata is the backticked
   `key: value` pairs on the next non-empty line, or the `- key: value` bullets
   that follow it.
3. Link keys (`satisfies`, `decisions`, `affects`, `adds`, `modifies`, `removes`,
   `covers`, `from`, `superseded-by`) become links; `none` is skipped.
4. Any other ID in prose becomes a `mentions` link, so typos are caught too.
5. A derived requirement (`DES-<NAME>-<NNN>`) is defined by a heading like a
   requirement, in any spec file; its parent comes from its ID, not its file, so
   a design's `<name>/` folder needs no front matter (REQ-DERIVED-001).
6. Status-line pairs are the backticked `key: value` spans; the text between
   them (` | `, `·` or a space) is ignored (REQ-PARSE-002.5, ADR-0009).

## Trade-offs and limits

markdown-it-py (CommonMark preset) finds the structure: headings, code blocks,
HTML and inline code. speck reads its own conventions only from the lines it
reports as prose, so anything a Markdown viewer shows as code or hides as a
comment is ignored (ADR-0005, TP-0001). Front matter keeps its own small reader
because the format is a YAML subset, not Markdown.
