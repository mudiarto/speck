# Tasks: Parse Markdown with markdown-it-py

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Tests first
- [x] Failing tests for REQ-PARSE-001.3, REQ-PARSE-007.3, TP-0001.4 and TP-0001.5

## Data
- [x] Add `markdown-it-py` to the dependencies (ADR-0005)
- [x] `read_markdown` in `parse.py`; rebuild `parse_markdown` on it

## Logic
- [x] `queries.section_text` finds section ends with `read_markdown`

## Interface
- [x] None

## Impact (2026-11-22)

Re-check each file, update it, then move its pin to the current revision.

- [x] [design] `speck/architecture/components/parser.md:4` satisfies REQ-PARSE-001@1 -> @2 (stale-pin)
- [x] [design] `speck/architecture/components/parser.md:4` satisfies REQ-PARSE-007@1 -> @2 (stale-pin)
- [x] [design] `speck/architecture/domain-model.md:4` satisfies REQ-PARSE-001@1 -> @2 (stale-pin)
- [x] [data] `src/speck/model.py:6` implements REQ-PARSE-001@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:6` implements REQ-PARSE-001@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:6` implements REQ-PARSE-007@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:244` implements REQ-PARSE-001@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:244` implements REQ-PARSE-007@1 -> @2 (stale-pin)
- [x] [data] `src/speck/parse.py:357` implements REQ-PARSE-001@1 -> @2 (stale-pin)
- [x] [test] `tests/test_parse.py:15` verifies REQ-PARSE-001.1@1 -> @2 (stale-pin)
- [x] [test] `tests/test_parse.py:23` verifies REQ-PARSE-001.2@1 -> @2 (stale-pin)
- [x] [test] `tests/test_parse.py:78` verifies REQ-PARSE-007.1@1 -> @2 (stale-pin)
- [x] [test] `tests/test_parse.py:86` verifies REQ-PARSE-007.2@1 -> @2 (stale-pin)
- [x] [spec] `speck/tests/tp-0001-parser-edge-cases.md:10` covers REQ-PARSE-001.1@1 -> @2 (stale-pin)
