---
id: CHG-2026-11-22-parse-markdown-with-markdown-it-py
status: done
adds: []
modifies: [REQ-PARSE-001, REQ-PARSE-007]
removes: []
decisions: [ADR-0005]
---
# Parse Markdown with markdown-it-py

## Why

speck misread ordinary Markdown: a requirement inside an HTML comment still
counted, an ID in an indented code block became a mention, and a four-backtick
fence hid every requirement after it.

## What changes

- Headings, code and comments are found the way any Markdown viewer finds them.
- A requirement inside `<!-- -->` is ignored, so you can comment out a draft.
- IDs inside HTML comments are notes, not mentions.

## Out of scope

- Changing the spec format itself (status lines, bullets, front matter).
- Tables, footnotes and other non-CommonMark extensions.

## Risks and open questions

- One new dependency (ADR-0005).
