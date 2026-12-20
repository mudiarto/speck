<!-- documents: REQ-CHANGE-005@1, REQ-CHANGE-006@1, REQ-PARSE-009@1, ADR-0002, ADR-0011, ADR-0016 -->
# Install

speck has three parts:

- **The commands** (`speck-check`, `speck-new` and others). They are Python, and
  [uv](https://docs.astral.sh/uv/) installs them.
- **The front end** (`speck`). It is a [just](https://just.systems/) file that runs
  the commands as `speck check`, `speck new` and so on. It needs just 1.46 or later.
- **The skills and agents**. These are instructions for your AI agent.

Install all three from one clone. Then one `git pull` updates all three.

## 1. Install the tools

Do this one time.

```sh
# macOS
brew install uv just

# Linux, or macOS without Homebrew
curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install rust-just          # gives the `just` command
```

## 2. Clone speck and install it

```sh
git clone https://github.com/mudiarto/speck ~/src/speck
cd ~/src/speck
just install
```

`just install` installs the commands and the front end. It also links the skills
and agents into `~/.claude/` for Claude Code.

| Option | What it does |
| --- | --- |
| `--agent all` | Also link the skills for Codex. |
| `--agent none` | Do not link skills or agents. |
| `--dry-run` | Show what would change, and change nothing. |

If `just install` says that `~/.local/bin` is not on your PATH, run
`uv tool update-shell`. Then open a new terminal.

## 3. Make sure it works

Open a new terminal, then run:

```sh
speck              # shows the help
speck selftest     # runs the built-in checks
```

## 4. Start a spec in your repo

Go to your app's repo. First see what speck will write:

```sh
speck init --dry-run
```

Then write it:

```sh
speck init
```

`speck init` writes the `speck/` folder, `AGENTS.md` and `speck.toml`. It never
overwrites a file that exists. The `speck.toml` it writes holds the current
[format version](formats.md).

You can also ask your agent to start for you: "use speck-guide to start a spec
for my app". The `speck-guide` skill asks you questions and writes the first
files with you. See [Skills and agents](skills.md).

## Bring your own conventions

A convention is a standing rule for code, such as "every function has type
hints". speck starts each repo with two rules. The first: public functions, classes
and complicated logic say what they do and why, and code that directly delivers a
spec item names it in an `implements:` tag on its own line. The second: code is correct and safe. Add your
own rules in one of these ways:

- **For every new repo:** run `just personal-template` in the speck clone. It
  copies the starter `coding.md` to `~/.config/speck/templates/init/coding.md`.
  Add your rules to that file as `### CONV-CODE-NNN:` sections. `speck init` then
  starts every new repo with them.
- **For one repo:** run `speck new conv CODE "Rule title"`, or ask the
  `speck-architect` skill to turn your style into rules.

speck looks for your templates in `$SPECK_TEMPLATES` first, then in
`$XDG_CONFIG_HOME/speck/templates`, then in `~/.config/speck/templates`. Any
template can be replaced this way, for example `just personal-template requirement.md`.

When a project rule and a personal rule do not agree, the project rule wins.

## Optional: the EGM plugin

The `speck-review` skill uses fresh reviewers from Google's
[Elephant-Goldfish Model (EGM)](https://github.com/google/elephant-goldfish-model)
plugin. Only `speck-review` needs it. Install it in Claude Code:

```sh
claude plugin marketplace add google/elephant-goldfish-model
claude plugin install egm@egm
```

Then start a new Claude Code session.

## Other agents

- **Claude Code** loads skills from `~/.claude/skills/` (all projects) and
  `.claude/skills/` (one repo). `just install` links them into `~/.claude/skills/`.
  To give one repo its own copies, run
  `mkdir -p .claude/skills && cp -R ~/src/speck/skills/* .claude/skills/` and
  commit them.
- **Codex** loads skills from `~/.agents/skills/`. Run `just install --agent codex`.
- **Other agents** that read the [Agent Skills](https://agentskills.io/) format:
  link or copy each `skills/<name>/` folder into the agent's skills folder.
- **Agents without skills** can still follow the `AGENTS.md` file that
  `speck init` writes. It holds the rules that every agent must keep.

## Update and remove

| Command (in the speck clone) | What it does |
| --- | --- |
| `just update` | Pull the latest speck and install it again. |
| `just uninstall` | Remove the commands, and the skill and agent links that point into this clone. |
| `just` | List every command. |

Next: [Working with your agent](agent-workflow.md).
