---
id: CHG-LONG_TAG_LINES-20261212
status: done         # draft | approved | in-progress | done | dropped
adds: [REQ-CHECK-013]
modifies: []
removes: []
decisions: []
---
# Long tag lines

## Why

CONV-CODE-006 said a tag keeps all its IDs on one line, so a module that implements
many requirements gets a line far past the project's line length (up to 343
characters here). Wrapping is not an option, because speck reads only the tag's own
line. A tag can be repeated instead, and the user wants a setting that says when to
split.

## What changes

- New `tag_line_length` key in `speck.toml` `[speck]`. When set, `speck-check` warns
  `long-tag` on a tag line longer than the limit that names more than one ID.
- CONV-CODE-006 is reworded: every line of tag IDs carries the tag; split a long tag
  by repeating it.
- This repo sets `tag_line_length = 120`, matching ruff's `line-length`, and splits
  its long tag lines.

## Out of scope

- Reading the limit from ruff or black settings: speck stays tool-neutral; the repo
  sets the number once.
- Long `satisfies:` lists in spec front matter; they are not code tags.
- An auto-fix that splits lines.

## Risks and open questions

- None; the warning is off unless `tag_line_length` is set.
