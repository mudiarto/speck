---
id: ADR-0002
status: accepted
date: 2026-11-22
area: tech
affects: [DES-cli, DES-parser]
---
# Python commands on a shared library, joined by a just file

## Context and problem

The tool is a family of related commands (index, check, trace, ...). The owner's
conventions favour small single-purpose CLIs (pippy) combined with a just file
(justlet). Pippy forbids shared modules, but every command needs the same parser.

## Decision drivers

- One data model that every command agrees on.
- Small, predictable commands an agent can call one at a time.
- Few dependencies; Python is the owner's main scripting language.

## Options

- A. One CLI with subcommands.
- B. Independent pippy scripts that each copy the parser.
- C. A shared library with one thin command per job, plus a `speck` justlet.

## Decision

Chosen: C. Each command keeps pippy's interface contract (stdout results only,
`--json`, exit codes 0/1/2, `--dry-run`, `--help --json`) but imports the shared
library. Dependencies: `cyclopts` for argument parsing only. Front matter is parsed
by a small built-in YAML subset parser instead of PyYAML (principle 6).

## Consequences

- Good: inside-out structure is visible in the package layout.
- Good: the justlet gives humans one entry point (`speck check`) and lets chains
  like `speck verify` live outside Python.
- Bad: front matter must stay within the supported YAML subset.

## Confirmation

CONV-CODE-001 is checked by a test that imports each layer and inspects its imports.
