# Documentation conventions

Standing rules for the user docs in `docs/`. The spec says what speck does; the docs
explain it to people.

### CONV-DOC-001: User docs pin the spec they describe
`status: active` | `from: REQ-CHECK-015, REQ-PARSE-010` | `check: speck-check (stale-doc), review`

Every page in `docs/` SHALL start with one or more `documents:` tags, in an HTML
comment, that name the requirements, decisions and conventions the page explains,
with requirements pinned to their current revision. A change that adds or changes a
command, a skill, an agent, a setting, the ID grammar or the speck format SHALL
update the pages that describe it in the same change, and move their pins to the
new revisions. A new feature that no page describes yet SHALL get a section on the
closest page, with a tag. To split a long tag, repeat it on a new line
(CONV-CODE-006).

```markdown
<!-- documents: REQ-CHECK-008@1, REQ-CHECK-015@1 -->
<!-- documents: ADR-0003 -->
```

Why: docs drift when nothing ties them to the spec; a pin turns a changed promise
into a `stale-doc` warning and an item in `speck-impact`, so the agent that changes
the spec also sees the docs it must update.

### CONV-DOC-002: Docs use simplified technical English
`status: active` | `from: GOAL-003` | `check: review`

Pages in `docs/` SHALL follow the "80% of ASD-STE100" style: short sentences (about
20 words or fewer), one instruction or fact per sentence, active voice, the
imperative for instructions, and one word for one meaning (for example always
"requirement", never "story" or "ticket"). Explain a term the first time it is
used, or link to its definition. Use plain ASCII, except in commands and foreign
text.
Why: readers include people new to speck and people who read English as a second
language; simple, consistent sentences are faster to read and harder to misread.
