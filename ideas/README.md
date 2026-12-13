# Ideas

Directions we are exploring but have not decided on. Nothing here is a promise:
the spec in `speck/` is the only source of truth. speck does not read this folder,
so IDs written here are not checked and sketched requirements are not real items.

## How it works

- One folder per idea: `ideas/<slug>/README.md`, plus any notes, experiments or
  research files beside it.
- Each idea README starts with: status, date started, the question it explores,
  and what would decide it.
- Status is one of `exploring`, `parked`, `adopted` or `dropped`.
- When an idea is decided, record the outcome in its README (for `adopted`: the
  CHG or ADR that took it into the spec), then move the folder to `archives/`
  and its row to the archive table below.

## Open

| Idea | Status | Started | Question |
| --- | --- | --- | --- |
| [speck-lsp](speck-lsp/README.md) | exploring | 2026-12-12 | Can a small language server make spec IDs live links in any file in the editor? |
| [speck-adopt](speck-adopt/README.md) | parked | 2026-11-30 | Can speck build a spec from an existing codebase, to help understand it? |
| [speck-map](speck-map/README.md) | parked | 2026-12-02 | Can a committed text map link code symbols to spec IDs, kept current from git? |
| [speck-clean](speck-clean/README.md) | parked | 2026-12-02 | Can I use speck on someone else's repo and merge changes with no trace of it? |

## Archive

| Idea | Outcome | Closed | Result |
| --- | --- | --- | --- |
