---
id: ADR-0020
status: accepted
date: 2026-12-12
area: tech
affects: [REQ-PARSE-009, REQ-CHECK-014, DES-MODEL, DES-CLI]
---
# Version the speck format and migrate with a guide

## Context and problem

ADR-0019 changed the shape of design, derived-rule and change IDs. Every repo that
used speck before it now fails `speck-check` with hundreds of dangling links, and
nothing tells the reader, human or agent, that the cause is a format change rather
than a broken spec. Repos need to say which format they are written in, and
there needs to be a way to bring an old repo up to date. How should speck version
its format, and how should a repo be migrated?

## Decision drivers

- A repo written in an older format must fail clearly, with one finding that names
  the cause and the fix, not a flood of misleading errors.
- Every repo that exists today has no version, so "no version" must mean the
  original format.
- Migrations need judgment: an ID in prose may be an example, two old names may
  map to one new name, and IDs may live outside the globs speck reads.
- Keep the CLI small: a migration runs once per repo per format change.

## Options

- A. No version; document breaking changes in release notes.
- B. A format version in `speck.toml`, checked by `speck-check`, plus a
  `speck-migrate` command that rewrites the repo.
- C. A format version in `speck.toml`, checked by `speck-check`, plus a
  `speck-migrate` skill: an agent follows one written guide per format step and
  asks the user where judgment is needed. Guides may give `sed`/`rg` commands
  and helper scripts that ship with the skill.

## Decision

Option C. The repo records `format = "<major>.<minor>"` in the `[speck]` table of
`speck.toml`; a missing key, or a missing `speck.toml`, means `0.1`, the format
before ADR-0019. ADR-0019 is format `0.2`. `speck-check` compares the repo's
format with the one it reads and, on a mismatch, reports one error and nothing
else (REQ-CHECK-014). The format is a string, compared part by part as numbers,
so `0.10` comes after `0.9`.

While the major part is 0, any minor bump may break repos. Every format change
bumps the version and adds a guide `skills/speck-migrate/migrations/<from>-to-<to>.md`
(CONV-CODE-007).

Option B was rejected: each migration would be code that runs once per repo and
still cannot decide whether `DES-store.R1` in a sentence is an example. Option A
leaves the reader to guess from a flood of errors.

## Consequences

- Good: an old repo fails with one clear error that names the skill to run.
- Good: no migration code in the CLI; a guide is cheaper to write than a command
  and can stop and ask.
- Bad: a migration depends on an agent following the guide; `speck-check` after the
  migration is the safety net.
- Bad: tests and fixtures that run `speck-check` need a `speck.toml` with the
  current format.

## Confirmation

`speck-check` reports `format-outdated` on a repo without `format` (test). The
guide for 0.1 to 0.2 is tried on this repo at `cec8b82`, the last commit before
ADR-0019.
