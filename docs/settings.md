<!-- documents: REQ-CHANGE-002@1, REQ-CHANGE-006@1, REQ-CHANGE-009@1, REQ-CHECK-013@1, REQ-LOOP-007@1 -->
<!-- documents: REQ-LOOP-012@2, REQ-PARSE-005@1, REQ-PARSE-009@1, REQ-PARSE-010@1 -->
# Settings

speck reads its settings from `speck.toml` in the repo's root folder. Every key
is optional. Without the file, speck uses the defaults below, and takes the
format to be `0.1`.

## The `[speck]` table

```toml
[speck]
format = "0.2"
spec_dir = "speck"
code = ["src/**/*.py"]
tests = ["tests/**/*.py"]
docs = ["docs/**/*.md"]
tag_line_length = 120
```

| Key | Default | What it does |
| --- | --- | --- |
| `format` | `"0.1"` | The speck format the repo is written in. Write it as a string. See [Format versions](formats.md). |
| `spec_dir` | `"speck"` | The folder that holds the spec. |
| `code` | `["src/**/*.py"]` | The code files. speck reads their `implements:` tags. |
| `tests` | `["tests/**/*.py"]` | The test files. speck reads their `verifies:` tags. |
| `docs` | `["docs/**/*.md"]` | The user docs. speck reads only their `documents:` tags. Files in `spec_dir` are never read as docs. |
| `tag_line_length` | not set | When set, `speck check` warns `long-tag` for a longer tag line with more than one ID, and `speck fmt --write` splits such lines. Use your formatter's line length. |

The globs are relative to the repo root. `**` matches any number of folders.

## The `[speck.layers]` table

Layers put `speck impact` lists in build order: data, then logic, then
interface. Only your repo knows which files are in which layer.

```toml
[speck.layers]
data = ["src/app/model.py"]
logic = ["src/app/rules.py"]
interface = ["src/app/cli.py"]
```

## The `[loop]` table

These are the settings for `speck loop`. The values below are the defaults.

```toml
[loop]
agent = ["claude", "-p"]            # a command that takes the prompt as its last argument
verify = ["speck-check --strict"]   # add your tests, for example "uv run pytest"
max_iterations = 50
max_attempts = 3
approve = "promises"                # or "all-spec-changes"
review = []                         # gates "design" and/or "code"
```

| Key | What it does |
| --- | --- |
| `agent` | The command that runs one work item. |
| `verify` | Shell commands that must all pass after each work item. |
| `max_iterations` | The most work items in one run. |
| `max_attempts` | How many times a task can fail before it is marked stuck and waits for you. |
| `approve` | What the agent must ask you to approve: new promises only, or every spec change. |
| `review` | Review gates. With `"design"`, the loop reviews a change before its first task. With `"code"`, before it closes the change. |

An unattended `claude -p` cannot answer permission prompts. Allow the tools it
needs first, for example in the project's `.claude/settings.json`
([permissions](https://code.claude.com/docs/en/settings)):

```json
{
  "permissions": {
    "allow": ["Edit", "Write", "Bash(speck:*)", "Bash(speck-*:*)", "Bash(uv run:*)", "Bash(git add:*)", "Bash(git commit:*)"]
  }
}
```

## Personal templates

These are not in `speck.toml`, because they belong to you, not to the repo.
`speck init` and `speck new` use your own copy of a template when one exists.
speck looks in `$SPECK_TEMPLATES`, then `$XDG_CONFIG_HOME/speck/templates`, then
`~/.config/speck/templates`. See [Install](install.md#bring-your-own-conventions).

Next: [Format versions](formats.md).
