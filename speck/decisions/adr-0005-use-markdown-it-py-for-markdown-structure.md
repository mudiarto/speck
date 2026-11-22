---
id: ADR-0005
status: accepted
date: 2026-11-22
area: tech
affects: [REQ-PARSE-001, REQ-PARSE-007, QUAL-004]
---
# Use markdown-it-py for Markdown structure

## Context and problem

The v0.1 parser read Markdown one line at a time with a few regular expressions.
It misread three ordinary cases: a heading inside an HTML comment became an item,
a line in an indented code block became a mention, and a four-backtick fence that
contains a three-backtick line made it lose track of every heading after it.
Should speck keep patching its own reader, or use a real Markdown parser?

## Decision drivers

- Correct on any Markdown a person may write (principle 2, readable first).
- Exact source lines, so findings can say `file:line`.
- Few dependencies (principle 6), pure Python, fast (QUAL-004).

## Options

- A. Keep the line parser and add a rule per edge case. No dependency, but the
  CommonMark spec has hundreds of examples and we would rediscover them one bug
  at a time.
- B. [markdown-it-py](https://github.com/executablebooks/markdown-it-py): CommonMark
  compliant, maintained by the Executable Books project (MyST, Jupyter Book), and
  every block token carries its source line range (`Token.map`). One small
  dependency (`mdurl`).
- C. [mistune](https://github.com/lepture/mistune): fast, but not fully CommonMark
  compliant.
- D. [marko](https://github.com/frostming/marko): CommonMark compliant, but source
  line tracking was not confirmed.

## Decision

Chosen: B, in the `commonmark` preset. markdown-it-py finds the structure
(headings, code, HTML, inline code); speck still reads its own conventions (status
lines, `- key: value` bullets, IDs, `[NEEDS CLARIFICATION]`) from the lines it
reports as prose. Front matter keeps speck's own small reader, so no plugin is
needed.

## Consequences

- Good: headings, code and comments are found exactly as any Markdown viewer
  shows them; `section_text` and the parser share one reading of the file.
- Good: a commented-out requirement is a draft that speck ignores.
- Bad: one runtime dependency.
- Bad: when inline code wraps onto a second line, CommonMark folds that line
  break into a space, so later mentions in the same paragraph report a line one
  too early. Rare in practice; the item is still right.

## Confirmation

TP-0001 cases pass; `pyproject.toml` lists `markdown-it-py` with a major-version
bound; `parse.py` is the only module that imports `markdown_it`.
