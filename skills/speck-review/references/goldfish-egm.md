# Goldfish reviews with EGM

This file is the only place where speck-review knows about the
Elephant-Goldfish Model (EGM) plugin. To use another reviewer backend, replace
this file and step 0 of `SKILL.md`; the gates and their checklists stay
(ADR-0008).

Sources: [EGM repository](https://github.com/google/elephant-goldfish-model),
[Claude Code integration](https://github.com/google/elephant-goldfish-model/blob/main/docs/claude.md).
Written against EGM v0.1.1 (2026-11).

## What speck-review uses from EGM

EGM ships skills (`/egm:egm-review`, `/egm:egm-review-loop`, ...) and reviewer
subagents. The skills set `disable-model-invocation: true`, so another skill
cannot call them, and their workflow edits the target document. speck-review
uses only the **reviewer subagents**. Each one runs in a fresh context with
`omitClaudeMd: true` (no CLAUDE.md, no conversation history) and only the
tools Read, Grep and Glob, so it cannot change files.

| Subagent type | Persona | Used at |
| --- | --- | --- |
| `egm:egm-comprehension` | Paraphrases the document as a fresh reader; gaps in the paraphrase are ambiguities | `spec` |
| `egm:egm-design` | Architecture and design critic | `spec`, `design` |
| `egm:egm-zoom-out` | Skeptical architect: YAGNI, simplicity, reuse of what exists | `spec` |
| `egm:egm-implementation-readiness` | Can a coder build this without guessing? | `design` |
| `egm:egm-codebase-details` | Does the document match the actual code? | `design`, `code` |

## Reviewers per gate

| Gate | Target (the review bundle) | Reviewers and standard | Reading list |
| --- | --- | --- | --- |
| `spec` | `.speck/review/<CHG-ID>-spec.md` | `egm-comprehension` with **no** standard (it tests whether the text stands alone); `egm-design` with `gate-spec.md`; `egm-zoom-out` with `gate-spec.md` and EGM's `zoom-out-standard` | `speck/product/vision.md`, `speck/product/principles.md`, the capability files the change touches, `speck/decisions/` |
| `design` | `.speck/review/<CHG-ID>-design.md` | `egm-implementation-readiness` with `gate-design.md` and EGM's `implementation-readiness-standard`; `egm-design` with `gate-design.md` | `speck/architecture/`, `speck/decisions/`, `speck/conventions/`, and the existing source files the design names |
| `code` | `.speck/review/<CHG-ID>-code.md` | `egm-codebase-details` with `gate-code.md` | every file in `git diff --name-only <default-branch>...HEAD`, plus `speck/conventions/` |

WHY not `egm-structural`: it checks a document against the mandatory headings
of a template standard, and speck's checklists are not heading templates;
`speck check` already checks speck's structure.

WHY no EGM `feature-spec-standard` at the spec gate: it requires every
document to argue alternatives. In speck, alternatives live in ADRs, and a
requirement states one promise (ADR-0001), so that rule would flag every
requirement.

## How to spawn each reviewer

Use your Agent tool with the subagent type from the table. Start a **new**
agent for each reviewer; never fork this conversation or resume an earlier
reviewer. Run the reviewers of one gate in parallel and wait for all of them.

Give each one exactly this, with absolute paths, and nothing from your own
reasoning:

```text
Mode: REVIEW
TargetFile: <absolute path to the review bundle>
SemanticTarget: full file
Target Standard: <absolute path to this skill's references/gate-<gate>.md>
                 [and EGM standard: <name>, when the table names one]
GoldfishContext: <absolute paths of the reading list, one per line>

Report findings with severity (Blocker, Major, Nit), the file and line or the
spec ID they concern, what is wrong, and why it matters.
```

For `egm-comprehension`, leave out `Target Standard` and `GoldfishContext`: it
reads the bundle alone. It starts its report with a paraphrase ("What this
proposes"). Compare that paraphrase with what the user intended: where it
differs, the spec says something other than what was meant, and that is a
finding even when the reviewer raised none.

Notes from EGM's Claude Code guide:

- Reviewers cannot open URLs. Save a page as a file and pass its path.
- Reviewers read the checklist from this skill's folder, outside the project.
  Claude Code may ask the user to approve that read; in a headless run the user
  must allow it in their permission settings first.
- If a reviewer cannot read its target or standard, it reports an incomplete
  review. Treat that as **not run**.

## Collecting findings

Map EGM severities to speck's: 🔴 Blocker → `blocking`, 🟡 Major → `should`,
🟢 Nit → `nit`. You may raise or lower one level with a reason (for example, a
Major that leaves a scenario untestable is `blocking`). Retry a reviewer that
fails once; if it fails again, record it as `not run`.

Do not run `egm-resolve` or `egm-review-loop`: they apply fixes to the target,
and speck-review leaves every decision to the user.
