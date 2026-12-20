---
id: CHG-WARN_ABOUT_UNBUILT_REQUIREMENTS-20261220
status: done         # draft | approved | in-progress | done | dropped
adds: [REQ-CHECK-017]
modifies: []
removes: []
decisions: []
---
# Warn about unbuilt requirements

## Why

When an agent builds a requirement and forgets its `implements:` tag, `speck-check`
says nothing; only `speck-status` shows it. A check that every function has a tag
would not help, because nothing can tell a helper from a forgotten tag.

## What changes

- `speck-check` warns `not-built` for each active requirement that no code names.
- `speck-status`, the loop and the viewers take `not-built` from that finding, so
  an `implements:` tag in a test file no longer counts as built.

## Out of scope

- Quality requirements: some are kept by no single piece of code.
- A second place that delivers a requirement without a tag, code nobody asked for,
  and untrue tags. Review finds those.

## Risks and open questions

- A repo whose spec is ahead of its code gets new warnings, so
  `speck-check --strict` fails there until the requirements are built.
