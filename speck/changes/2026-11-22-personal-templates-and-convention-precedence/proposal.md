---
id: CHG-2026-11-22-personal-templates-and-convention-precedence
status: done
adds: [REQ-CHANGE-006]
modifies: []
removes: []
decisions: []
---
# Personal templates and convention precedence

## Why

Every speck user has their own coding style. `speck init` gave every new repo the
same empty `coding.md`, so each user retyped their conventions per project, and
nothing said which rule wins when a personal instruction file and a project
convention disagree.

## What changes

- A personal template folder (`$SPECK_TEMPLATES`, else
  `~/.config/speck/templates`) overrides any built-in template with the same
  path. Put your own `init/coding.md` there and every new repo starts with your
  conventions; `requirement.md`, `adr.md` and the rest can be overridden too.
- The starter `AGENTS.md`, speck's own `AGENTS.md`, and the agents say that the
  project's conventions win over personal instructions such as `~/.claude/CLAUDE.md`.
- speck-architect offers to turn the user's coding style into `CONV-CODE-*` rules
  when `coding.md` is still empty.

## Out of scope

- Merging personal and built-in templates; a personal file replaces the built-in one.

## Risks and open questions

- None.
