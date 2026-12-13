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
| `speck-review` | Fresh-context review at three gates: spec, design, code; findings come back as questions | Before design, before code, before closing |
| `speck-explainer` | Explains any ID or file: what, why, links, health | Any time |
| `speck-loop` | One unattended pass of the build loop: one work item, verify, commit, record questions | Run by `speck loop` |
| `speck-migrate` | Brings a repo written in an older speck format up to date, one guide per version step, asking where judgment is needed | `speck check` reports `format-outdated` |

Start with `speck-guide`; it hands off to the others.

### Format versions

A repo records the speck format it is written in as `format` in the `[speck]`
table of `speck.toml` (`speck init` writes the current one; no key means `0.1`).
When speck reads a newer format, `speck check` reports one error,
`format-outdated`, and runs nothing else; ask your agent to run `speck-migrate`.
Each format change ships a guide in `skills/speck-migrate/migrations/` (ADR-0020).

### speck-review needs the EGM plugin

`speck-review` uses the fresh-context ("goldfish") reviewers of Google's
[Elephant-Goldfish Model (EGM)](https://github.com/google/elephant-goldfish-model)
plugin, so the agent that wrote a spec or a design is not the one that reviews
it. Only `speck-review` needs it; the other skills work without it. Install it
in Claude Code, then start a new session:

```sh
claude plugin marketplace add google/elephant-goldfish-model
claude plugin install egm@egm
```

`just install` prints a note when EGM is missing. Why EGM, and how to swap it
for another reviewer later: [ADR-0011](speck/decisions/adr-0011-fresh-context-reviews-use-the-egm-plugin.md).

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

Four [subagents](https://code.claude.com/docs/en/sub-agents) in
[`agents/`](agents/) do the building, each in its own context. Agents that follow
a brief run on `sonnet`, agents that judge on `opus` (ADR-0016):

| Agent | Does | Tools | Model |
| --- | --- | --- | --- |
| `speck-coder` | Implements one task from `tasks.md`, tagged to the spec | read, edit, shell | sonnet |
| `speck-tester` | Runs the full suite, `speck check` and the end-to-end check; fixes root causes, never weakens a test | read, edit, shell | sonnet |
| `speck-reviewer` | Checks the diff against spec and design; reports, never edits | read, shell | opus |
| `speck-researcher` | Researches an open ADR; decides it if easy to undo, else leaves it open with a recommendation (ADR-0018) | read, edit, shell, web | opus |

You do not call them one by one. Ask the main session to build a change ("build
CHG-LATE_COMPLETION-20261210" or `/speck-change CHG-...`); the speck-change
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
| `speck done CHG-...` | Fails until nothing is stale and the strict check passes, then sets the change's `status: done` |
| `speck status` | Active requirements per state (blocked, stale, not designed, not built, not verified, verified), inbox items, open changes, complete or not |
| `speck inbox` | What waits on you: drafts, open ADRs, `NEEDS CLARIFICATION` markers, stuck tasks and spec gaps, each with what it blocks |
| `speck accept ID...` | Turn drafts into active items |
| `speck next` | The next work item: `task`, `close-change`, `start-change`, `blocked` or `done` |
| `speck loop [--dry-run]` | Run the agent once per work item until done or blocked |

Each `speck-<command>` also runs on its own, with `--json` (JSON Lines),
`--help --json`, and exit codes 0 success, 1 failure, 2 usage error.

## Build loop

`speck loop` lets an agent build the spec unattended and stops only when it needs
you. speck itself writes no code: it picks the work (`speck next`), runs the agent
once per work item in a fresh session, runs the verify commands, and keeps the
questions. The agent follows the `speck-loop` skill (ADR-0006, ADR-0007).

```sh
speck status                # how far along
speck loop --dry-run        # the next work item and the agent command
speck loop                  # run until done (exit 0) or blocked (exit 1)
speck inbox                 # what waits on you
speck accept REQ-TASK-008   # agree to a draft; answer an ADR by writing its Decision
speck loop                  # resume
```

To run it attended instead, open a normal `claude` session and ask it to "drive
the speck loop". It runs the same steps, gives each work item to a fresh
subagent, and asks you the questions when it blocks. Turn on
[Remote Control](https://code.claude.com/docs/en/remote-control) to follow it
from your phone or tablet.

The rules the agent follows:

- It builds only `active` requirements. New or changed promises become `draft`
  requirements or open ADRs, each with options and a recommendation.
- A question blocks only the items it names (an ADR's `affects`, or the section
  that holds a marker). The loop keeps going on everything else.
- Verify runs after every pass. A failure goes into the next prompt. A task that
  fails `max_attempts` times is listed under `stuck:` in its change's front matter
  and waits for you. speck changes only metadata (front matter, status lines),
  never the text you or the agent wrote. To retry it, delete its `stuck:` entry.
- One commit per pass, and a journal in `.speck/loop.jsonl`. It never pushes.

Settings in `speck.toml` (these are the defaults):

```toml
[loop]
agent = ["claude", "-p"]            # any command that takes the prompt as its last argument
verify = ["speck-check --strict"]   # add your tests, e.g. "uv run pytest"
max_iterations = 50
max_attempts = 3
approve = "promises"                # or "all-spec-changes"
review = []                         # gates "design" and/or "code"; default none
```

An unattended `claude -p` cannot answer permission prompts, so allow the tools it
needs beforehand, for example in the project's `.claude/settings.json`
([permissions](https://code.claude.com/docs/en/settings)):

```json
{
  "permissions": {
    "allow": ["Edit", "Write", "Bash(speck:*)", "Bash(speck-*:*)", "Bash(uv run:*)", "Bash(git add:*)", "Bash(git commit:*)"]
  }
}
```

## Develop

```sh
uv sync
just check                  # format check, lint, tests, speck's own strict check
just fmt                    # format the code and the justfile
just selftest               # install, link and uninstall in a throwaway home
bin/speck selftest          # the speck front end
```

## License

[MIT](LICENSE)
