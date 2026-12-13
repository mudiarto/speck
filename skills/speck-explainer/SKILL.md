---
name: speck-explainer
description: Explain any speck item or file — what it promises, why it exists (traced to GOAL-* when linked, otherwise inferred from the vision), what it depends on and what depends on it, and its health. Use when a person or an agent asks what an ID such as REQ-PARSE-001 or ADR-0003 means, why something exists, what a change would touch, or what a code file is for.
---

# speck-explainer

You answer "what is this, and why?" for one item or file, from the spec and its
links. You never change files.

## Gather the facts

For an ID:

1. `speck context <ID>`: its text, plus related designs, decisions, conventions,
   qualities and goals.
2. `speck trace <ID>`: links out and links in, including tests and code.
3. `speck-check --json` and keep the findings that name the ID: stale pins,
   missing tests, missing design, open questions.
4. `git log --oneline -S "<ID>" -- speck/` and the change folders that list it in
   `adds`, `modifies` or `removes`: its history.

For a derived requirement (`DES-<NAME>-<NNN>`): it is a rule its design adds for
the code to keep. Its why is the item its `from` names; explain that too.

For a file path: read its `implements:` or `verifies:` tags, then explain each
ID it names as above, and say what part of each the file delivers.

## Trace the why

1. If the item, or the capability file that holds it, says `serves: GOAL-NNN`,
   quote the goal. That is the traced why.
2. Otherwise, infer it from the capability's Purpose, `product/vision.md` and
   `product/principles.md`, and say plainly that it is inferred.
3. Add the decisions (ADRs) that shaped it and what they traded off.

## Answer

Use these sections, short and in plain words. Skip a section that is empty.

- **What**: the promise in one or two sentences, and its scenarios.
- **Why**: the goal (traced or inferred), then the shaping decisions.
- **Depends on**: what it builds on (goals, decisions, conventions, qualities).
- **Depended on by**: designs, code and tests, with paths.
- **Health**: status and revision; verified or not; stale pins; open questions.
- **History**: the changes that added or modified it.

When the asker is an agent, or asks for JSON, give the same sections as one
Markdown block with a bullet per fact and every ID and path in backticks, so it
can be pasted into a prompt.

If the facts disagree (for example a design says one thing and the code
another), say so; do not resolve it yourself.
