---
id: DES-FORMATTER
status: active
satisfies: [REQ-CHANGE-009@1, REQ-CHECK-016@1]
decisions: [ADR-0002]
code: [src/speck/fmt.py, src/speck/commands/fmt.py]
---
# Formatter

## Responsibility

Put the IDs of tags and front matter link lists into ID order, so `speck-fmt --write`
clears every `unsorted-ids` and `long-tag` warning it can. The judging lives in the
parser (DES-PARSER), so `speck-check` and `speck-fmt` agree on what is unsorted;
this component only rewrites.

## Data model

| Entity | Fields | Invariants | Needed by |
| --- | --- | --- | --- |
| `TagLine` (parse) | `line`, `head` (text up to `<tag>:`), `references`, `suffix` (such as ` -->`) | the line holds only IDs and commas between head and suffix | REQ-CHECK-016 |
| `LinkList` (parse) | `lines` (tag lines; empty for front matter), `first_line`, `references` | a tag block is consecutive lines with the same head and suffix | REQ-CHECK-016 |

ID order is `model.id_sort_key`: kind in `KIND_ORDER` (GOAL, REQ, DES, ADR, TP, CONV,
QUAL, CHG), NAME, NUMBERS as a tuple of ints, pin.

## Interface

- `parse.tag_blocks(text, tag)`, `parse.front_matter_lists(text)`,
  `parse.is_unsorted(link_list)`, `parse.sorted_references(refs)`.
- `fmt.format_block(block, limit) -> list[str]`: one line when the block was one
  line and fits (or holds one ID); otherwise one line per kind, each split to stay
  within `limit`.
- `fmt.format_tags(text, tag, limit) -> str` and `fmt.format_spec(text) -> str` (front
  matter, then status lines and field bullets via `parse.metadata_values`): rewrite only
  blocks or lists that need it; every other character is kept.
- `fmt.plan_format(repo, config, read_text) -> list[PlannedWrite]`: one `UPDATE` per
  changed file; `scaffold.apply_writes` writes them.
- `speck-fmt [--write]`: lists `would format PATH` and exits 1, or writes and prints
  `formatted PATH`.

## Behaviour

- A front matter list keeps its key, brackets and trailing comment; a `- item` list
  keeps each item line whole and only reorders them.
- Lists that hold anything but IDs (such as `none`) are not touched.
- Status-line values are found only on lines the parser read as metadata
  (`ParsedFile.metadata_lines`), so backticked examples in prose stay as written.
- Formatting is stable: running `speck-fmt --write` twice changes nothing the second
  time.
