---
id: TP-0001
title: Parser edge cases
status: active
origin: known limits of the line-based parser (see DES-parser)
---
# Parser edge cases

## TP-0001.1: Headings inside fenced code are ignored
- covers: REQ-PARSE-001.1@1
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
- covers: none
- level: unit
- GIVEN a scenario whose first bullet is `- GIVEN a task: x`
- WHEN the file is parsed
- THEN the scenario has no fields
