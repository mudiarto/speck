# Tasks: Personal templates and convention precedence

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Data
- [x] `Config.template_dir` and `personal_template_dir(environ)` (REQ-CHANGE-006)

## Logic
- [x] `scaffold.template` prefers the personal copy; every planner passes it

## Interface
- [x] `cli.load_run_config` reads the environment; `speck-init` notes the folder it uses
- [x] `just personal-template [name]` copies a built-in template to start from

## Docs, agents and skills
- [x] Project conventions win over personal instructions: starter and own `AGENTS.md`, speck-coder, speck-reviewer
- [x] speck-architect turns the user's style into `CONV-CODE-*` rules
