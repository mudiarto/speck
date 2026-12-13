---
name: speck-migrate
description: Bring a speck repo written in an older speck format up to the format the installed speck reads, one version step at a time, by following a written guide per step and asking the user wherever judgment is needed. Use when speck-check reports format-outdated, when the user asks to migrate or upgrade a speck repo's format, or when a repo's speck.toml format is older than speck's.
---

# speck-migrate

A speck repo records the format it is written in as `format` in the `[speck]`
table of `speck.toml`; no key means `0.1` (ADR-0020). When the installed speck
reads a newer format, `speck-check` reports one error, `format-outdated`, and
runs no other rule. You bring the repo up to date by following one guide per
version step, in order.

You do the judgment; scripts do the bulk edits. Each guide says what changed,
how to find it, and where to stop and ask. The scripts in `scripts/` and the
commands in the guides are helpers: read what they print before you apply
anything.

## 1. Find where you are

1. Run `speck-check`. Read the error:
   - `format-outdated`: note the repo's format (`from`) and speck's (`to`).
   - `format-newer`: the repo is newer than the installed speck. Stop and tell
     the user to upgrade speck; do not migrate backwards.
   - No format error: nothing to migrate.
2. List the steps from `from` to `to`, using the guides in `migrations/`
   (`0.1-to-0.2.md`, then `0.2-to-0.3.md`, and so on). If a step has no guide,
   stop and tell the user.
3. Tell the user the steps you will run and what each changes (the first
   paragraph of each guide). Wait for a yes.

## 2. Prepare

1. `git status`: if the tree is not clean, stop and ask whether to commit or
   stash. Never discard work.
2. `git fetch origin`, then create a branch from the fresh main branch, for
   example `speck-format-<to>`.
3. Ask whether other branches with spec work are in flight. They will conflict
   with a rename; the user may want to merge them first.

## 3. Run each step

For each guide, in order:

1. Read the whole guide before you change anything.
2. Follow its steps. Wherever it says **Ask**, stop and ask the user; show the
   rows or lines in question, with your recommendation.
3. Finish with its **Verify** section. Errors that the step caused are yours to
   fix. Errors in the spec that were there before the migration (a dangling link
   that was dangling in the old format too) are not: list them for the user.
4. Set `format` in `speck.toml` to the step's target. Create `speck.toml` with
   just `[speck]` and `format = "<to>"` if the repo has none; speck's defaults
   cover the rest.
5. Commit this step on its own, with the guide's name and the counts in the
   message. Do not commit helper output such as the ID list.

## 4. Report

Tell the user, in plain words:

- the steps run and the commits made;
- what each **Ask** decided;
- what you could not change: IDs outside the repo (wikis, issue trackers,
  personal templates under `~/.config/speck/templates`), other branches;
- the final `speck-check --strict` result.

Do not push or open a PR unless the user asks.

## Rules

- Never rename files or folders unless the guide says so.
- Never bump an item's `rev` or move a pin's `@rev`: a migration changes how an
  ID is written, not what the item means.
- When a guide and the repo disagree (a shape the guide does not mention), stop
  and ask; do not invent a mapping.
