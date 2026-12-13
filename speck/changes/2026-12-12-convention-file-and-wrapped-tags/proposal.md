---
id: CHG-CONVENTION_FILE_AND_WRAPPED_TAGS-20261212
status: done         # draft | approved | in-progress | done | dropped
adds: [REQ-CHECK-012]
modifies: [REQ-CHANGE-004]
removes: []
decisions: []
---
# Convention file and wrapped tags

## Why

Two silent failures found while adding CONV-CODE-006:

- `speck-new conv CODE` wrote to a new `conventions/code.md`, although the `CODE`
  conventions live in `coding.md`.
- An ID on a line after an `implements:` or `verifies:` tag is dropped without a
  word, because speck reads only the tag's own line (REQ-PARSE-004).

## What changes

- A new convention is appended to the file that already holds its area.
- `speck-check` warns `wrapped-tag` when a line right after a tag holds only IDs.

## Out of scope

- Reading wrapped tags: one line per tag stays the rule (CONV-CODE-006).

## Risks and open questions

- None.
