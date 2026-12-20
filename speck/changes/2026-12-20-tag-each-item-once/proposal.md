---
id: CHG-TAG_EACH_ITEM_ONCE-20261220
status: done         # draft | approved | in-progress | done | dropped
adds: []
modifies: [CONV-CODE-002]
removes: []
decisions: []
---
# Tag each item once

## Why

A module tag repeated the requirements that its functions already name. Nobody
needs the copy: `rg 'implements:' <file>` lists what a file delivers. The copies had
drifted (21 mismatches in `src/`), and each revision had to be pinned twice.

## What changes

- CONV-CODE-002: each item is tagged on the code that delivers it. The module tag
  names the file's component design and need not list the other items.
- The repeated IDs in `src/` are removed. Items that only a module tag named move
  to the code that delivers them, or go when the file does not deliver them.
- The starter convention, agents, skills and user guide say the same.

## Out of scope

- A rule or check against repeated IDs. A repeat is redundant, not wrong, and
  `stale-pin` already catches an old copy.

## Risks and open questions

- Repos that already repeat IDs stay valid, so the format version does not change.
