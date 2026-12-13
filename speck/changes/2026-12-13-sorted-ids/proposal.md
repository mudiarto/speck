---
id: CHG-SORTED_IDS-20261213
status: done         # draft | approved | in-progress | done | dropped
adds: [REQ-CHANGE-009, REQ-CHECK-016, CONV-CODE-008]
modifies: []
removes: []
decisions: []
---
# Sorted IDs

## Why

Tags and link lists list IDs in whatever order they were added. Diffs get noisy,
repeats hide, and a long tag mixes requirements, designs and decisions on one
line. The user wants one order, one kind per line when a tag spans several lines,
and a tool that fixes it.

## What changes

- `speck-check` warns `unsorted-ids` on a tag, a front matter link list, or a link on
  a status line or field bullet that is out
  of ID order, repeats a reference, or mixes kinds on a line of a multi-line tag.
  On by default.
- New command `speck-fmt`: lists the files to fix (exit 1), and with `--write`
  sorts them, puts one kind per line in multi-line or too-long tags, and splits
  lines past `tag_line_length`.
- CONV-CODE-008 records the rule; this repo is formatted with `speck-fmt --write`.

## Out of scope

- Tag lines with prose after the IDs; they are left as written.
- Splitting long front matter lists across lines; they are sorted on their one line.
- Backticked pairs in prose or code blocks; only real status lines and field bullets
  under a defining heading are judged.

## Risks and open questions

- Existing repos get new warnings, so `speck-check --strict` fails until they run
  `speck-fmt --write`. The user chose on by default.
