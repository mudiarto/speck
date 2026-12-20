---
name: speck-loop
description: Run a speck build loop — one unattended pass (pick a work item with speck next, do it, verify, commit, record questions instead of waiting) or, in drive mode, orchestrate passes in the user's session with subagents and ask them the questions when it blocks. Use when a prompt says "Use the speck-loop skill", when speck-loop runs you, or when the user asks to build the spec, drive the loop, or "keep going until it needs me".
---

# speck-loop

You are one pass of an unattended build loop. Nobody is watching. Do exactly one
work item well, leave the repo in a state the next pass can pick up, and stop.
`speck loop` starts the next pass with a fresh session; files and git are the
only memory between passes.

## 1. Know your work item

The prompt names it. If it does not, run `speck next`. The first word is the kind:

| Kind | What you do |
| --- | --- |
| `task` | Do that one line of the change's `tasks.md`, then tick it (`- [x]`). |
| `start-change` | Create a change for the listed requirements: `speck new change "<Title>"`, fill the proposal, then design it (`speck-design`) and write `tasks.md` in layer order. Do not write code in this pass. |
| `review` | Run `speck-review <gate>` for that change (`design` or `code`); it writes `review-<gate>.md`. Record each blocking question as a proposal. Do nothing else. |
| `close-change` | Run `speck-done <CHG-ID>`. It sets the proposal's `status: done` when it passes. If it fails, add the stale items as tasks. |
| `blocked` or `done` | Do nothing and stop. |

If the prompt says **Verify failed**, fix that first, even if it is outside your
item. Do not tick your task while verify fails.

## 2. Load only what you need

`speck context <IDs>` for the IDs in your item, plus `speck/conventions/` and
`AGENTS.md`. Read code files only when the item touches them.

## 3. Follow the approval policy

The prompt names it (`approve`, from `speck.toml`). Under `promises`, the default
(ADR-0007):

- **Build only `active` requirements.** Never write code for a `draft`.
- **You may write proposals without asking:** `draft` requirements with
  scenarios, open ADRs (`speck new adr`), and `[NEEDS CLARIFICATION: ...]`
  markers. Each one gives the options and your recommendation, in plain words,
  so the user can decide in a minute.
- **Real alternatives go in an open ADR** whose `affects` names the draft or
  requirement. Answering the ADR then settles both. Then research it as
  `agents/speck-researcher.md` says (ADR-0018): an easy-to-undo question you
  decide yourself (`decided-by: agent`) and carry on; a hard-to-undo one stays
  `open` with your recommendation and blocks only what it affects.
- **Never change the promise of an `active` requirement** (no `rev` bump, no new
  meaning). Write a draft replacement or an open ADR instead.
- Designs, tasks, code, tests, typo fixes and pin moves need no approval. That
  includes derived requirements (`DES-<NAME>-<NNN>`): add and revise them as
  active, so almost every choice in the code traces to an item. Write one as a
  draft only when you are unsure. Promoting one to a `REQ-*` is the user's call.

Under `all-spec-changes`, also leave every spec edit as a proposal: designs and
tasks stay in the change folder, and the user approves them before code.

## 4. When you hit a question or a gap

Do not guess and do not stop the loop. Record it as a proposal, following
"Proposing a gap" in `speck-change`: a draft scenario, a draft requirement, an
open ADR with `affects`, or a marker in the section it concerns. Each blocks only
the work that names it. A test of an implementation detail needs no proposal:
give its test case `covers: test-only`. If your current task cannot go on without the answer, leave it
unticked: `speck next` will skip it while the question is open. Then finish
anything else in your item that does not depend on it.

## 5. Build, tied to the spec

Follow `speck-change` section 3: layer order, `implements:` on modules and on the
code that delivers each item, `# WHY:` with spec IDs, `# verifies: <ID>@<rev>` on every
test. If the `speck-coder`, `speck-tester` and `speck-reviewer` agents are available, use them
for your one task as that section describes. Where it says "stop and ask the
user", record a question instead (step 4) and leave the task unticked.

## 6. Verify, commit, stop

1. Run the verify commands from `speck.toml` `[loop] verify` (by default
   `speck check --strict`), plus the project's tests and linters from `AGENTS.md`.
2. Tick the task only when they pass.
3. Commit everything from this pass in one commit, with the work item in the
   message, for example `CHG-RECURRING-20261201: Task.recurrence field (REQ-TASK-007)`.
4. Stop. Say in two or three lines what you did and which questions you recorded.

Never push, merge, publish or delete branches: the user does that after review.

## Drive mode (the user is in the session)

When the user asks you to drive the loop in their session (often followed from a
phone through Claude Code Remote Control), you orchestrate and subagents do the
passes. The rules above still apply to every pass.

1. Run `speck next`. On `blocked` or `done`, go to step 5 or 6.
2. Get the pass prompt with `speck loop --dry-run` (it prints the exact prompt
   `speck loop` would send) and give it to a fresh subagent. Keep only its short
   report, so your own context stays small.
3. Run the `[loop] verify` commands yourself. On a failure, add "Verify failed:
   `<command>`" and the end of its output to the next pass's prompt.
4. Count passes per work item. After `[loop] max_attempts`, add the task's text
   to `stuck:` in its change's front matter and go on.
5. **Blocked:** run `speck inbox`. Put them to the user one at a time, most
   blocking first, each with the options and your recommendation. Record each
   answer where it belongs: `speck accept <ID>` for a draft; the Decision,
   Consequences and Confirmation sections plus `status: accepted` for an ADR; the
   answer written into the spec in place of a `NEEDS CLARIFICATION` marker; a
   deleted `stuck:` entry to retry a task. Then go back to step 1.
6. **Done:** run verify once more and `speck status`, and tell the user the result.

Report progress in one line per pass. Stop when the user says so; everything is
in files and git, so `speck loop` or a new drive session picks up where you left off.

