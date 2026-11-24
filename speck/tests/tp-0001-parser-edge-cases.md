---
id: TP-0001
title: Parser edge cases
status: active
origin: Markdown that a line-by-line parser misreads (see DES-parser, ADR-0005)
---
# Parser edge cases

## TP-0001.1: Headings inside fenced code are ignored
- covers: REQ-PARSE-001.1@2
- level: unit
- GIVEN a spec file whose fenced code block contains `### REQ-X-001: Example`
- WHEN the file is parsed
- THEN no item `REQ-X-001` is recorded

## TP-0001.2: Comments after front matter values
- covers: REQ-PARSE-003.1@1
- level: unit
- GIVEN front matter `status: open   # open | accepted`
- WHEN the file is parsed
- THEN the status is `open`

## TP-0001.3: Status-like bullets inside scenarios are not metadata
- covers: REQ-PARSE-002.3@3
- level: unit
- GIVEN a scenario whose first bullet is `- GIVEN a task: x`
- WHEN the file is parsed
- THEN the scenario has no fields

## TP-0001.4: A longer fence can hold a shorter one
- covers: REQ-PARSE-001.1@2
- level: unit
- GIVEN a block fenced with four backticks that contains a three-backtick line,
  followed by `### REQ-X-002: After the fence`
- WHEN the file is parsed
- THEN item `REQ-X-002` is recorded

## TP-0001.5: Indented code is not prose
- covers: REQ-PARSE-007.2@2
- level: unit
- GIVEN a line indented four spaces after a blank line, containing `REQ-X-003`
- WHEN the file is parsed
- THEN no link to `REQ-X-003` is recorded
