<!-- documents: REQ-PARSE-009@1, REQ-CHECK-014@1, ADR-0019, ADR-0020, CONV-CODE-007 -->
# Format versions

The **speck format** is the set of rules for how the spec, the tags and
`speck.toml` are written. When a rule changes so that old files are no longer
valid, the format version goes up.

## Where the version is kept

Each repo records its format in `speck.toml`:

```toml
[speck]
format = "0.2"
```

Write the version as a string, in quotes. As a number, `0.10` would read as `0.1`.

- `speck init` writes the current format.
- A repo without the key, or without `speck.toml`, is format `0.1`.

## What happens on a mismatch

If the repo's format is not the one that your speck reads, `speck check` reports
one error and runs no other check. The other findings would be wrong in another
format.

| Error | Meaning | What to do |
| --- | --- | --- |
| `format-outdated` | The repo is older than your speck. | Migrate the repo (below). |
| `format-newer` | The repo is newer than your speck. | Update speck: `just update` in the speck clone. |

## How to migrate

Ask your agent to use the `speck-migrate` skill, for example "use speck-migrate
on this repo". The skill:

1. Finds the repo's version and the current version.
2. Tells you the plan and waits for your OK.
3. Makes a branch from a clean working tree.
4. Follows one written guide for each version step, for example `0.1` to `0.2`.
5. Asks you when a step needs judgment, such as an ID that it cannot map.
6. Runs `speck check --strict` and your tests after each step, and commits each step.

The guides are in `skills/speck-migrate/migrations/`. Each guide can include
small scripts that the agent runs. There is no `speck migrate` command: the agent
follows the guide and you stay in control (ADR-0020).

## The versions

| Version | What changed |
| --- | --- |
| `0.1` | The first format. It has no `format` key. |
| `0.2` | One grammar for all IDs (ADR-0019). Design IDs are upper case (`DES-parser` is now `DES-PARSER`). Derived requirements are numbered (`DES-parser.R2` is now `DES-PARSER-002`). Change IDs end in their date (`CHG-2026-11-22-speck-v0-1` is now `CHG-SPECK_V0_1-20261122`). |

## For speck developers

A change that makes old files invalid, or read in a new way, must do three
things (CONV-CODE-007):

1. Increase `FORMAT` in `src/speck/config.py`.
2. Set the same `format` in speck's own `speck.toml`.
3. Add a guide: `skills/speck-migrate/migrations/<from>-to-<to>.md`.

Then add the new version to the table above.
