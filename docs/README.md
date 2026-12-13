<!-- documents: CONV-DOC-001, CONV-DOC-002 -->
<p align="center"><img src="assets/logo.png" alt="speck logo" width="140"></p>

# speck guide

This guide explains what speck is, how to install it and how to use it every day.
Read the pages in this order if you are new. Each page also stands on its own.

| Page | Read it to learn |
| --- | --- |
| [Why speck](why.md) | The problem speck solves, and how |
| [Install](install.md) | How to install speck and start a spec in your repo |
| [Working with your agent](agent-workflow.md) | How to go from an empty repo to a finished change by talking to your agent |
| [IDs and links](ids.md) | How to name an item, and how code, tests and docs point to it |
| [A change from start to end](workflow.md) | The same steps as commands, in detail |
| [Commands](commands.md) | What each `speck` command does, with an example |
| [Checks](checks.md) | What each `speck check` finding means, and how to fix it |
| [Skills and agents](skills.md) | Which skill to use for which job |
| [Settings](settings.md) | Every key in `speck.toml` |
| [Format versions](formats.md) | What to do when `speck check` says `format-outdated` |

## Words used in this guide

- **spec**: the Markdown files in the `speck/` folder of your repo. They say what
  the software must do and why.
- **item**: one thing in the spec that has an ID, for example a requirement.
- **requirement**: one promise that the software keeps, with an ID such as
  `REQ-TASK-007`.
- **scenario**: one example of a requirement, in GIVEN, WHEN, THEN form.
- **revision** (`rev`): a number on a requirement. It goes up when the promise
  changes.
- **pin**: a reference to an item at one revision, for example `REQ-TASK-007@2`.
- **change**: one unit of work, in a folder under `speck/changes/`.
- **agent**: an AI coding tool, such as Claude Code or Codex.
- **skill**: written instructions that an agent loads for one job.

## This guide follows the spec

Each page names the spec items it explains in an HTML comment at its top. When
one of these items changes, `speck check` warns `stale-doc` until the page is
updated. See [IDs and links](ids.md#user-docs).
