---
id: DES-parser
status: active
satisfies: [REQ-PARSE-001@1, REQ-PARSE-002@1, REQ-PARSE-003@1, REQ-PARSE-004@1, REQ-PARSE-007@1, QUAL-004@1]
decisions: [ADR-0001, ADR-0002]
code: [src/speck/parse.py]
---
# Parser

## Responsibility

Turns files into `Item`, `Link` and `Marker` records and assembles the `Repo`.
Never judges: problems are found by DES-rules.

## Interface

- `parse_front_matter(text) -> (fields, body, body_start_line)`: a small YAML subset:
  `key: value`, `key: [a, b]`, block lists, `#` comments.
- `parse_markdown(path, text) -> ParsedFile`: items from front matter and headings,
  links from front matter, status lines, `- key: value` bullets, mentions in prose,
  and `[NEEDS CLARIFICATION: ...]` markers. Fenced code blocks are skipped.
- `parse_source(path, text, relation_kind) -> list[Link]`: `implements:` and
  `verifies:` tags in code and tests.
- `build_repo(root, config) -> Repo`.

## Behaviour

1. Front matter `id` defines a file-level item; the first `#` heading is its title.
2. A heading `#{2,6} <ID>: <title>` defines an item. Its metadata is the backticked
   `key: value` pairs on the next non-empty line, or the `- key: value` bullets
   that follow it.
3. Link keys (`satisfies`, `decisions`, `affects`, `adds`, `modifies`, `removes`,
   `covers`, `from`, `superseded-by`) become links; `none` is skipped.
4. Any other ID in prose becomes a `mentions` link, so typos are caught too.

## Trade-offs and limits

Line-based, not a CommonMark parser: simpler and dependency-free, at the cost of
odd Markdown (headings inside HTML blocks, for example) being misread (TP-0001).
