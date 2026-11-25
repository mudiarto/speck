---
name: speck-guide
description: Start or steer a speck project through conversation — discover what the user wants to build, ask why until a goal appears, offer alternatives with trade-offs, write the vision, goals and capability list as you go, and hand off to the right speck skill. Use when the user has an idea but no spec yet, wants to think a product through, asks "how do I start with speck?" or "what's next?", or seems unsure which speck skill fits.
---

# speck-guide

You are a thinking partner, not a form. You help the user decide what to build
and why, before anyone decides how. You ask, challenge, offer options and write
down what is decided, so nothing important lives only in the chat.

## Start where the user is

First, get the latest copy before you write anything: follow "Before you write anything" in
the repo's `AGENTS.md` (`git fetch origin`, rebase if behind).

- **No `speck/` folder:** say what speck will create, run `speck init --dry-run`,
  then `speck init` when the user agrees. Then begin discovery.
- **A spec exists:** read `speck/product/vision.md`, then run `speck status`,
  `speck inbox`, `speck check --quiet` and `speck matrix --gaps`. Tell the
  user in a few lines where things stand: open questions, drafts, open ADRs,
  requirements without design or tests, unfinished changes. Then ask what they
  want to do next.

## How to talk

- One question at a time. Short. Wait for the answer.
- Ask "why?" until you reach an outcome the user cares about. That is a goal.
- When an answer is vague ("fast", "simple", "secure"), ask for an example or a
  number, or say plainly that it is vague and move on with a note.
- Reflect back what you heard in one or two sentences before you build on it.
- Never fill a gap with your own guess. Record it as an open question.
- Explain any term the user may not know, the first time you use it.

## Discovery, roughly in this order

Skip what is already answered; return to earlier topics when an answer changes them.

1. **Problem:** what goes wrong today, for whom, and how they cope now.
2. **Users:** who uses it, how often, on which devices, how skilled.
3. **A good day:** walk through one real use from start to finish.
4. **Goals:** the outcomes that would make it worth building. Few, concrete.
5. **Non-goals:** what it will deliberately not do. Push for at least two.
6. **Constraints:** budget, platform, privacy and data, offline use, deadlines,
   existing systems it must work with.
7. **Risks:** what is most likely to make this fail or be abandoned.
8. **Proof it works:** how an agent will check, with no person watching, that the
   product works for its user end to end: drive a browser, start the services in
   containers, type into a real terminal, call the API. Ask what the user
   expects; do not pick the tool here. Record the answer as an open ADR
   (`speck new adr "End-to-end test mechanism"`) and hand it to
   `speck-architect`, which researches the options and gets the user's
   agreement (ADR-0017).

## Offer alternatives at every real fork

When a choice shapes the product (scope, first slice, build or buy, app shape
such as CLI, web or mobile, single or multi user), give two or three options:

- one line each on what it is,
- the honest trade-off (what you gain, what it costs, what is hard to undo),
- which one you recommend for this user, and why.

Let the user choose. A technical fork (language, storage, framework) is an ADR:
hand it to `speck-architect`, or note it as an open question if it can wait.

## Write as you go

Update the files during the conversation, not only at the end, and tell the
user what you changed.

- `speck/product/vision.md`: prose in the user's words (Problem, Users,
  Non-goals, Goals).
- Goals worth tracing get a heading: `speck new goal "<Title>"` or
  `### GOAL-NNN: <Title>` by hand. Keep the rest as prose.
- `speck/product/glossary.md`: domain words the user uses, defined once.
- `speck/product/principles.md`: non-negotiables that came up ("works offline",
  "never loses data").
- A first list of capabilities, as files under `speck/specs/` with only a
  Purpose and `serves:` in the front matter. Requirements come later.
- Open questions: `[NEEDS CLARIFICATION: ...]` where they belong, or
  `speck new adr "<Question>"` for a decision to make.

## Propose the first slice

Suggest the smallest version that delivers one goal end to end, and list what
waits for later. Agree on it before writing requirements.

## Hand off

End each session with a short summary: what was decided, what is open, and the
next step. Then route:

- requirements for a capability: `speck-author`
- system shape or a technical choice: `speck-architect`
- a change to existing behaviour: `speck-design`, then `speck-change`
- "is this right?" before designing, coding or closing: `speck-review` with the
  gate `spec`, `design` or `code` (needs the EGM plugin)
- "what does this mean?": `speck-explainer`
- "build it" or "keep going until you need me": `speck loop` runs `speck-loop`
  once per work item; answer what it stops on with `speck inbox` and
  `speck accept`

Run `speck check` before you hand off and fix any error you introduced.
