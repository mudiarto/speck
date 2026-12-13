<!-- documents: ADR-0006, ADR-0011, ADR-0016, ADR-0018, ADR-0020, REQ-LOOP-012@2 -->
# Skills and agents

A **skill** is a set of written instructions that your agent loads for one job.
speck's skills are in the `skills/` folder, one folder per skill. They use the
open [Agent Skills](https://agentskills.io/) format, so Claude Code, Codex and
other agents can use them. The skills call the `speck` commands, so install
those first. See [Install](install.md).

To use a skill, ask for it by name ("use speck-guide to start a spec for my
app"), or type `/speck-guide` in Claude Code.

## Which skill to use

| Skill | Use it when | What it does |
| --- | --- | --- |
| `speck-guide` | You start out, or you ask "what next?" | Asks why until the goal is clear, offers options, writes the vision, goals and capabilities, then hands off to the right skill. |
| `speck-author` | You have an idea or a feature to capture | Writes requirements and scenarios: what the software must do. |
| `speck-architect` | You start a project, or face a big choice | Shapes the system: overview, qualities, components, decisions, conventions. |
| `speck-design` | Before code, for each change | Reviews the spec diff, updates the component designs and writes `tasks.md` for the coder. |
| `speck-change` | You build a feature or fix a bug | Takes a change from proposal to `speck done`, with every part linked to the spec. |
| `speck-review` | Before design, before code, or before you close | A fresh reviewer checks the spec, the design or the code. Findings come back as questions. |
| `speck-explainer` | You want to understand an ID or a file | Explains what it promises, why it exists, what it links to and its health. |
| `speck-loop` | `speck loop` runs it, or you ask to "drive the loop" | Does one work item: build, verify, commit, record questions. |
| `speck-migrate` | `speck check` reports `format-outdated` | Brings the repo up to the current format, one step at a time, and asks you where judgment is needed. |

Start with `speck-guide`. It tells you which skill comes next.

## The agents (Claude Code)

Four agents do the building. Each one runs in its own context, so it starts with
only what its task needs. Agents that follow a brief use `sonnet`. Agents that
judge use `opus` (ADR-0016).

| Agent | What it does | Can edit | Model |
| --- | --- | --- | --- |
| `speck-coder` | Builds one task from `tasks.md`, linked to the spec. | yes | sonnet |
| `speck-tester` | Runs all tests and `speck check`. Fixes the cause of a failure. Never weakens a test. | yes | sonnet |
| `speck-reviewer` | Checks the diff against the spec and the design. Reports only. | no | opus |
| `speck-researcher` | Researches an open decision. Decides it if it is easy to undo; if not, leaves it open with a recommendation (ADR-0018). | yes | opus |

You do not call the agents one by one. Ask the main session to build a change,
for example "build CHG-LATE_COMPLETION-20261210". The `speck-change` skill sends
each task to the coder, then the tester, then the reviewer. It stops to ask you
only for a spec question, a test that it cannot fix, or a review finding that is
still open after two rounds.

Without these agents (in Codex or other agents), the same skill does the steps
itself.

## How they hand off

```text
speck-guide --> speck-author --> speck-design --> speck-change --> speck done
     |               ^                                 |
     v               |                                 v
speck-architect -----+                      speck-coder, speck-tester,
                                            speck-reviewer
speck-review: at the spec, design and code gates
speck-explainer: at any time
```

## speck-review needs EGM

`speck-review` uses the fresh reviewers of the
[Elephant-Goldfish Model (EGM)](https://github.com/google/elephant-goldfish-model)
plugin. The agent that wrote a spec is then not the one that reviews it
(ADR-0011). [Install](install.md#optional-the-egm-plugin) shows how to add it.

Next: [Settings](settings.md).
