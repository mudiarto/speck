# speck

Requirements, design and decisions as Markdown, checked like code.

speck (spec + Spock) is a small toolkit for spec-first development with AI
coding agents. The Markdown spec in your repo becomes your interface to the
software: you review requirements, designs and decisions; agents write the code
and tests and tie every part back to the spec; `speck check` proves they agree.

## How it works

```text
speck/
  product/        vision and goals (GOAL-*), principles, glossary
  specs/          WHAT the system does, one file per capability (REQ-*)
  architecture/   overview (QUAL-*), domain model, component designs (DES-*)
  decisions/      decisions and open questions (ADR-*)
  conventions/    standing rules for code and UI (CONV-*)
  tests/          test plans beyond the spec scenarios (TP-*)
  changes/        one folder per change: proposal + tasks (CHG-*)
```

- Requirements are EARS sentences with GIVEN/WHEN/THEN scenarios and a revision:
  `### REQ-TASK-007: Recurring tasks` + `` `status: active` · `rev: 2` ``.
- Designs, code and tests point up at what they serve, pinned to a revision:
  `satisfies: [REQ-TASK-007@2]`, `implements: REQ-TASK-007@2`, `# verifies: REQ-TASK-007.1@2`.
- Bump `rev` when a promise changes; every older pin becomes a `stale-pin` error and
  an item on the change's to-do list (`speck impact`).

speck's own spec is in [`speck/`](speck/README.md); speck checks itself.

## Install

speck has two parts: the `speck-*` commands (Python, installed with
[uv](https://docs.astral.sh/uv/)) and the `speck` front end that chains them
(a [just](https://just.systems/) file, needs just 1.46+). Install both from one
clone, so a `git pull` updates the commands, the front end and the skills together.

1. Install the tools (once):

   ```sh
   # macOS
   brew install uv just

   # Linux (or macOS without Homebrew)
   curl -LsSf https://astral.sh/uv/install.sh | sh
   uv tool install rust-just          # provides the `just` command
   ```

2. Clone speck and install it:

   ```sh
   git clone https://github.com/mudiarto/speck ~/src/speck
   cd ~/src/speck
   just install          # speck-* commands, `speck` front end, skills and subagents for Claude Code
   ```

   `just install --agent all` also links the skills for Codex, `--agent none`
   skips them, and `--dry-run` shows what would change. If it says `~/.local/bin`
   is not on your PATH, run `uv tool update-shell`.

3. Check it works (open a new terminal first):

   ```sh
   speck              # shows the help
   speck selftest     # runs the built-in checks
   ```

Later: `just update` pulls and reinstalls; `just uninstall` removes the commands
and only the skill and agent links that point into this clone. Run `just` in the clone to
see every command.

To start a spec in an app repo, run `speck init --dry-run` there, then
`speck init`, or let the `speck-guide` skill do it with you.

## Your conventions

Coding style is personal, so speck ships only one starter rule (code links to
the spec) and lets you bring your own:

- **For every new repo:** run `just personal-template` in the speck clone. It
  copies the starter `coding.md` to `~/.config/speck/templates/init/coding.md`
  (or `$SPECK_TEMPLATES/init/coding.md`). Add your rules there as
  `### CONV-CODE-NNN:` sections; `speck init` then starts every repo with them.
  Any other template can be overridden the same way, for example
  `just personal-template requirement.md`.
- **For one repo:** add rules with `speck new conv CODE "<Rule>"`, or ask the
  `speck-architect` skill to turn your style into rules.
- **Habits for every session:** general preferences can also live in
  `~/.claude/CLAUDE.md`.

When they disagree, the project wins: the `AGENTS.md` that `speck init` writes
says `speck/conventions/` comes before personal instruction files, and
`speck-reviewer` reviews against the project's rules.

## Skills

The skills live in [`skills/`](skills/), one folder per skill with a `SKILL.md`.
They use the open [Agent Skills](https://agentskills.io/) format and call the
`speck` commands above, so install those first.

| Skill | Role | When |
| --- | --- | --- |
| `speck-guide` | Discovery partner: asks why, offers alternatives, writes vision, goals and capabilities, routes to the next skill | Starting out, or "what's next?" |
| `speck-author` | Writes requirements and scenarios (what) | An idea or feature to capture |
| `speck-architect` | Shapes the system: overview, qualities, components, ADRs | Project start, big choices |
| `speck-design` | Reviews a change and writes the coder's brief (data model, contracts, tasks) | Before code, per change |
| `speck-change` | Builds and closes a change, every part tied to the spec | Implementation |
| `speck-explainer` | Explains any ID or file: what, why, links, health | Any time |

Start with `speck-guide`; it hands off to the others.

### Claude Code

Claude Code loads personal skills from `~/.claude/skills/<name>/SKILL.md` and
project skills from `.claude/skills/<name>/SKILL.md`, and follows symlinked
skill folders ([docs](https://code.claude.com/docs/en/skills)). Symlinks keep
the skills current: `git pull` in your clone updates them.

`just install` already links every skill into `~/.claude/skills/` for you, so
every project sees them. By hand, that is:

```sh
mkdir -p ~/.claude/skills
for skill in ~/src/speck/skills/*/; do ln -sfn "$skill" ~/.claude/skills/; done
```

```sh
# For one repo only (commit the copies so collaborators and cloud sessions get them)
mkdir -p .claude/skills && cp -R ~/src/speck/skills/* .claude/skills/
```

Start a new Claude Code session so it picks them up. Use a skill by asking for
it ("use speck-guide to start a spec for my app") or by typing `/speck-guide`.

### Subagents (Claude Code)

Three [subagents](https://code.claude.com/docs/en/sub-agents) in
[`agents/`](agents/) do the building, each in its own context:

| Agent | Does | Tools |
| --- | --- | --- |
| `speck-coder` | Implements one task from `tasks.md`, tagged to the spec | read, edit, shell |
| `speck-tester` | Runs the full suite and `speck check`; fixes root causes, never weakens a test | read, edit, shell |
| `speck-reviewer` | Checks the diff against spec and design; reports, never edits | read, shell |

You do not call them one by one. Ask the main session to build a change ("build
CHG-2026-12-10-late-completion" or `/speck-change CHG-...`); the speck-change
skill sends each task to the coder, then the tester, then the reviewer, and
stops to ask you only for spec questions, tests it cannot fix, or review findings
still open after two rounds. Without the agents (Codex, other agents), the same
skill runs the loop itself.

`just install` links them into `~/.claude/agents/`. By hand, link or copy
`agents/*.md` there, or into a repo's `.claude/agents/`.

### Codex

Codex loads skills from `~/.agents/skills` (you) and `.agents/skills` (a repo),
and follows symlinks ([docs](https://learn.chatgpt.com/docs/build-skills)).
`just install --agent codex` (or `all`) links them; by hand:

```sh
mkdir -p ~/.agents/skills
for skill in ~/src/speck/skills/*/; do ln -sfn "$skill" ~/.agents/skills/; done
```

### Other agents

Any agent that supports the Agent Skills format can use the same folders: link
or copy each `skills/<name>/` folder into that agent's skills directory. An agent
without skill support can still follow the repo's `AGENTS.md` (written by
`speck init`), which holds the rules every agent must keep: spec first, every
module tagged with `implements:`, every test with `verifies:`, and `speck check`
before finishing.

## Commands

| Command | Does |
| --- | --- |
| `speck init` | Scaffold `speck/`, `AGENTS.md`, `speck.toml` (never overwrites) |
| `speck new req TASK "Title"` | Next free ID from a template (`req`, `adr`, `change`, `design`, `tp`, `conv`) |
| `speck check [--strict]` | Integrity rules: duplicates, dangling and retired links, stale pins, missing scenarios, designs and tests, untraced code |
| `speck trace ID` | Everything linked to one ID |
| `speck context ID...` | The spec text an agent needs, as Markdown |
| `speck matrix [--gaps]` | Requirements against designs, tests and code |
| `speck impact CHG-... [--write]` | Files a change makes stale, ordered data → logic → interface → tests |
| `speck done CHG-...` | Fails until nothing is stale and the strict check passes |

Each `speck-<command>` also runs on its own, with `--json` (JSON Lines),
`--help --json`, and exit codes 0 success, 1 failure, 2 usage error.

## Develop

```sh
uv sync
just check                  # format check, lint, tests, speck's own strict check
just fmt                    # format the code and the justfile
just selftest               # install, link and uninstall in a throwaway home
bin/speck selftest          # the speck front end
```
