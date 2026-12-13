<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.png">
    <img src="docs/assets/logo.png" alt="speck" width="140">
  </picture>
</p>

# speck

Requirements, design and decisions as Markdown, checked like code.

speck (spec + Spock) is a small toolkit for spec-first development with AI
coding agents. The Markdown spec in your repo becomes your interface to the
software: you review requirements, designs and decisions; agents write the code
and tests and tie every part back to the spec; `speck check` proves they agree.

**Read the guide: [mudiarto.github.io/speck](https://mudiarto.github.io/speck/)**
(source in [docs/](docs/README.md)). It explains [why speck exists](docs/why.md),
[how to install it](docs/install.md),
[how to work with your agent](docs/agent-workflow.md), [the IDs](docs/ids.md),
[a change from start to end](docs/workflow.md), [the commands](docs/commands.md),
[the checks](docs/checks.md), [the skills and agents](docs/skills.md),
[the settings](docs/settings.md) and [format versions](docs/formats.md).

## How it works

```text
speck/
  product/        vision and goals (GOAL-*), principles, glossary
  specs/          WHAT the system does, one file per capability (REQ-*)
  architecture/   overview (QUAL-*), domain model, component designs (DES-*)
  decisions/      decisions and open questions (ADR-*)
  conventions/    standing rules for code and docs (CONV-*)
  tests/          test plans beyond the spec scenarios (TP-*)
  changes/        one folder per change: proposal + tasks (CHG-*)
```

- Requirements are EARS sentences with GIVEN/WHEN/THEN scenarios and a revision:
  `### REQ-TASK-007: Recurring tasks` + `` `status: active` · `rev: 2` ``.
- Designs, code, tests and user docs point up at what they serve, pinned to a
  revision: `satisfies: [REQ-TASK-007@2]`, `implements: REQ-TASK-007@2`,
  `# verifies: REQ-TASK-007.1@2`.
- Bump `rev` when a promise changes; every older pin becomes a `stale-pin` error
  (or a `stale-doc` warning in docs) and an item on the change's to-do list
  (`speck impact`).

speck's own spec is in [`speck/`](speck/README.md); speck checks itself.

## Quick install

```sh
brew install uv just                  # or see docs/install.md for Linux
git clone https://github.com/mudiarto/speck ~/src/speck
cd ~/src/speck && just install        # commands, `speck` front end, skills and agents
speck selftest                        # in a new terminal
```

Then, in your app's repo: `speck init --dry-run`, then `speck init`, or ask your
agent to "use speck-guide to start a spec for my app". Details, other agents and
options: [docs/install.md](docs/install.md).

## Develop

```sh
uv sync
just check                  # format check, lint, tests, speck's own strict check
just fmt                    # format the code and the justfile
just selftest               # install, link and uninstall in a throwaway home
bin/speck selftest          # the speck front end
```

The user guide in `docs/` is kept like code: each page pins the spec items it
explains, and `speck check` warns `stale-doc` when one falls behind
(`speck/conventions/doc.md`).

## License

[MIT](LICENSE)
