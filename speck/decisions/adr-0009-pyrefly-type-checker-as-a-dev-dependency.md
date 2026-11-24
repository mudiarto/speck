---
id: ADR-0009
status: accepted
date: 2026-11-23
area: tech
affects: [CONV-CODE-005]
---
# pyrefly is the type checker, as a dev-only dependency

## Context and problem

CONV-CODE-005 requires type hints on every function, but nothing checks them, so
they can drift or be wrong. A type checker would enforce them. Principle 6 asks for
a reason for each new dependency, and the checker must not become a runtime
dependency of the installed `speck` commands.

## Decision drivers

- A stable 1.x release, so rules do not change between minor versions.
- Fast enough to run on every `just check`.
- Runs through `uv run`, like ruff and pytest, with config in `pyproject.toml`.

## Options

- A. pyrefly (1.x).
- B. ty (Astral, 0.0.x): fast, but pre-release, so its rules may still change.
- C. mypy: mature, but slower and a second tool style next to ruff and uv.
- D. No type checker.

## Decision

Chosen: A. Add `pyrefly>=1.5,<2` to the `dev` dependency group only; it is never
imported by speck and is not installed with `uv tool install`. Configure it under
`[tool.pyrefly]` in `pyproject.toml` (sources `src` and `tests`, Python 3.11, the
project floor). Run it as `uv run pyrefly check`, in `just check` and in the
"Before you finish" list of AGENTS.md. Suppressions use
`# pyrefly: ignore[code]  # WHY: ...`, never a blanket switch-off.
Not chosen: ty, until it reaches 1.0; mypy, for speed and tool consistency.

## Consequences

- Good: type hints are checked, not only written.
- Bad: one more dev tool to keep current; pyrefly's rules may add findings on upgrade.

## Confirmation

`uv run pyrefly check` reports no errors; it runs in `just check`. Review against
CONV-CODE-005 for hints the checker does not require, such as test annotations.
