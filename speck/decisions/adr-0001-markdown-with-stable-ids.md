---
id: ADR-0001
status: accepted
date: 2026-11-22
area: tech
affects: [REQ-PARSE-001, REQ-PARSE-003]
---
# Specs are Markdown files with stable IDs

## Context and problem

The spec must be easy for a person to read and review, cheap for an agent to load,
and checkable by a tool. Which format?

## Decision drivers

- Readable on GitHub and in any editor; reviewable as a diff.
- Grep-able identifiers that code and tests can point at.
- No server, no database, no lock-in.

## Options

- A. Markdown with headings that carry IDs, YAML front matter for file-level items.
- B. One YAML file per item, as in Doorstop.
- C. Sphinx-Needs directives in reStructuredText or MyST.

## Decision

Chosen: A, because it is the only option that reads like ordinary documentation
while still giving every item a stable ID. It blends OpenSpec's living specs,
EARS sentences, MADR decisions and Doorstop-style checks.

## Consequences

- Good: the docs are the interface; no tool is needed to read them.
- Good: `grep -rn REQ-CHECK-008` finds the spec, design, tests and code at once.
- Bad: speck needs its own small parser, and odd Markdown can confuse it.

## Confirmation

`speck-check` runs on this repo's own spec in CI and must pass.
