<!-- documents: REQ-CHANGE-001@1, REQ-CHANGE-003@1, REQ-CHANGE-004@3, REQ-CHANGE-005@1, REQ-CHANGE-007@1 -->
<!-- documents: REQ-CHANGE-009@1, REQ-CHECK-011@1, REQ-GRAPH-001@1, REQ-LOOP-003@3, REQ-LOOP-004@2, REQ-LOOP-005@1 -->
<!-- documents: REQ-LOOP-006@1, REQ-LOOP-008@1, REQ-PARSE-006@1, REQ-PICK-001@2, REQ-PICK-007@2, REQ-TRACE-001@1 -->
<!-- documents: REQ-TRACE-002@2, REQ-TRACE-003@1 -->
# Commands

Run each command in your repo's root folder. You can type a command in two ways:

- `speck check`: the front end. It runs the command and sometimes a helper step
  first. Run `speck` alone to see the list.
- `speck-check`: the command itself. Use this form in scripts and agent settings.

## Rules for every command

- Results go to stdout. Errors and notes go to stderr.
- `--json` prints JSON Lines (one JSON object per line).
- `--help` prints the help. `--help --json` prints it as JSON.
- `--root DIR` (or `-C DIR`) runs the command on another repo folder (all but `speck browse`).
- Exit codes: `0` success, `1` failure, `2` usage error.
- A command that writes files has `--dry-run`, and never overwrites a file.

## Start

| Command | What it does |
| --- | --- |
| `speck init` | Write `speck/`, `AGENTS.md` and `speck.toml` in the current repo. Files that exist are kept. |
| `speck new KIND ...` | Make a new item from a template, with the next free ID. |

`speck new` kinds:

| Kind | Example | Writes |
| --- | --- | --- |
| `req` | `speck new req TASK "Recurring tasks"` | a requirement at the end of the capability's file |
| `adr` | `speck new adr "Sync strategy"` | a decision file |
| `change` | `speck new change "Late completion"` | a change folder with `proposal.md` and `tasks.md` |
| `design` | `speck new design "Store"` | a component design file |
| `derived` | `speck new derived DES-STORE "Cache expires after 5 minutes"` | a derived requirement in its design's file |
| `tp` | `speck new tp "Import edge cases"` | a test plan file |
| `conv` | `speck new conv CODE "Type hints everywhere"` | a convention in the area's file under `conventions/` |
| `goal` | `speck new goal "Fast feedback"` | a goal in `product/vision.md` |

## Check

| Command | What it does |
| --- | --- |
| `speck check` | Check that the spec, designs, code, tests and docs agree. It exits 1 if there is an error. |
| `speck check --strict` | The same, but a warning also makes it exit 1. Use this before you finish. |
| `speck verify` | Run `speck check`, then list the requirements that have no design, test or code. |
| `speck matrix` | Show a table: each requirement with its designs, tests and code. `--gaps` shows only the rows with something missing. |

[Checks](checks.md) explains each finding.

## Explore

| Command | What it does |
| --- | --- |
| `speck trace ID` | Show everything that links to one ID, and everything it links to. |
| `speck context ID...` | Print the spec text that an agent needs for these IDs, as Markdown: each item's section, and the designs, decisions, conventions and goals linked to it. |
| `speck browse` | Browse the spec in the terminal. Right arrow follows links, left arrow goes back, Enter opens the item in your editor. Needs [fzf](https://github.com/junegunn/fzf) and `$EDITOR`. |
| `speck graph` | Print the spec as nodes and edges. `--json` gives one JSON document, for other tools. |
| `speck index` | Write `.speck/index.jsonl`, a cache of every item and link. You can delete it at any time. |

## Change

| Command | What it does |
| --- | --- |
| `speck impact CHG-...` | List every link that the change makes stale, in layer order: designs, data, logic, interface, tests, docs. |
| `speck impact CHG-... --write` | Add the list to the change's `tasks.md`. |
| `speck done CHG-...` | Close the change. It fails while any link is stale or the strict check fails. |
| `speck fmt` | List the files whose tags or front matter lists are not in ID order. It exits 1 if there are any. |
| `speck fmt --write` | Sort them: IDs in ID order, one kind per line in a tag of several lines, and long tags split. Nothing else in the file changes. |

## Progress and the loop

| Command | What it does |
| --- | --- |
| `speck status` | Count the active requirements in each state: blocked, stale, not designed, not built, not verified, verified. |
| `speck inbox` | List what waits for you: drafts, open decisions, `NEEDS CLARIFICATION` markers, stuck tasks and spec gaps. Each entry says what it blocks. |
| `speck accept ID...` | Agree to drafts, draft changes, and decisions that an agent made. |
| `speck next` | Print the next work item: `task`, `review`, `close-change`, `start-change`, `blocked` or `done`. |
| `speck loop` | Run the agent once for each work item, until all is done or something blocks. `--dry-run` shows the next step only. |

To answer an open decision, write its Decision section. `speck accept` does not
answer it.

Next: [Checks](checks.md).
