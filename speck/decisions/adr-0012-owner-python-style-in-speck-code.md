---
id: ADR-0012
status: accepted
date: 2026-11-23
area: tech
affects: [CONV-CODE-002, CONV-CODE-005]
---
# The owner's Python style applies to speck's own code

## Context and problem

The owner keeps a personal Python style (type hints, Google-style docstrings that
explain purpose, defensive code, small functions, plain ASCII comments). speck's own
conventions say only how code names its spec. AGENTS.md puts project rules before
personal ones, so the personal style only counts if the project adopts it. Which parts
does speck's code adopt, and where do speck's own rules win?

## Decision drivers

- One style, so agents do not guess between two rule sets.
- speck's layer and purity rules (ADR-0002) must stay intact.
- Python 3.11 stays supported (`requires-python` is a spec-level choice).

## Options

- A. Leave the conventions alone; follow the personal style only by habit.
- B. Adopt the personal style in the conventions, merged with speck's rules.

## Decision

Chosen: B. Docstrings become Google style and still carry the `implements:` tag
(CONV-CODE-002). `# WHY:` comments say what and why in two or three lines and cite a
spec ID. A new CONV-CODE-005 adds typing, f-strings, small functions, boundary
validation and ASCII. Not adopted: Python 3.12+ (stays 3.11+), and object-oriented
patterns beyond data classes, because CONV-CODE-004 keeps logic as pure functions.
Existing code is brought in line when it is next changed, not in one sweep.

## Consequences

- Good: agents and the owner read one rule set.
- Bad: docstrings get longer; older modules stay terse until touched.

## Confirmation

Review against CONV-CODE-002 and CONV-CODE-005; `speck-check` still enforces the
`implements:` tags. No automatic check for docstring sections yet.
