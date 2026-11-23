# Architecture overview

arc42-lite: the sections a small tool needs.

## Goals and quality requirements

### QUAL-001: Machine-readable output
`status: active` · `rev: 1`

Every command SHALL accept `--json` and then write one JSON object per line on
stdout, and errors as JSON objects on stderr.

### QUAL-002: Predictable exit codes
`status: active` · `rev: 1`

Every command SHALL exit 0 on success, 1 on a runtime failure or failed check, and
2 on a usage error.

### QUAL-003: Safe writes
`status: active` · `rev: 2`

Every command that writes files SHALL support `--dry-run` and SHALL NOT overwrite
an existing file, except for a deterministic edit that the command's help names,
such as appending to a file it owns, changing a status, revision or checkbox, or
adding to front matter. It SHALL NOT rewrite free text that people or agents wrote.

### QUAL-004: Cheap enough to run on every commit
`status: active` · `rev: 1`

Every speck command SHALL build its picture of the repo in one pass over the
files, and SHALL NOT need the network, a database or a background service.

WHY no time limit: wall-clock time depends on the machine, so a number would make
a flaky test. This names what keeps speck fast instead.

## Constraints

- Python 3.11+ (standard-library `tomllib`), run through `uv` (ADR-0002).
- No database or server; plain files only (ADR-0001).

## Context

```mermaid
flowchart LR
  dev([Developer]) -- edits docs, reviews diffs --> repo[(App repo: speck/, src/, tests/)]
  agent([Coding agent]) -- reads context, writes code + tests --> repo
  agent -- runs --> speck[speck commands]
  dev -- runs --> speck
  speck -- reads --> repo
  speck -- writes cache --> idx[(.speck/index.jsonl)]
```

## Solution strategy

One shared library built in layers (data, logic, interface), with thin command-line programs on top and a
`just` file that chains them (ADR-0002). The library turns the repo into a
`Repo` of items and links once per run; every command is a query over that model.

## Building blocks

```mermaid
flowchart TB
  subgraph interface[Interface]
    justlet[speck justlet] --> cmds[speck-* commands]
    cmds --> cli[cli.py: Output, run]
  end
  subgraph logic[Logic]
    rules[rules.py] & queries[queries.py] & scaffold[scaffold.py]
  end
  subgraph data[Data]
    parse[parse.py] --> model[model.py]
    config[config.py]
  end
  cmds --> rules & queries & scaffold
  rules & queries & scaffold --> parse
```

| Block | Design |
| --- | --- |
| `model.py`, `config.py` | DES-model |
| `parse.py` | DES-parser |
| `rules.py` | DES-rules |
| `queries.py` | DES-queries |
| `scaffold.py`, templates | DES-scaffold |
| `cli.py`, `commands/`, `speck` justlet | DES-cli |

## Crosscutting concepts

- Links point upward: a file names the IDs it serves (see the domain model).
- Code and tests name the spec with `implements:` and `verifies:` tags (CONV-CODE-002).

## Risks and technical debt

- Markdown structure comes from markdown-it-py (ADR-0005), so speck follows its
  releases; the dependency is bounded to one major version.
