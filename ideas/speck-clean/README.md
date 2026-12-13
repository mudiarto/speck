# speck-clean: use speck on a repo where only you use speck

- Status: parked (2026-12-12: not needed for the current project)
- Started: 2026-12-02
- Question: can I build features with speck on someone else's repo and merge
  changes that hold no trace of speck, while keeping the spec and map locally?
- Decides it: one real feature merged upstream with a clean diff, and the local
  spec and map still correct afterwards.
- Related: [speck-adopt](../speck-adopt/README.md) builds the spec;
  [speck-map](../speck-map/README.md) holds the links outside the code.

## Idea: avoid the need to clean

The artifacts you never commit need no cleaning. "Overlay" means two things:

- **Where the files live:** spec, map and config sit in a folder the upstream repo
  never tracks (listed in `.git/info/exclude`, which is local and not committed),
  ideally its own private git repo so the spec has history. The code repo's
  commits stay pure upstream code.
- **Where links live:** in the map, never as comments in the code.

The second does not have to depend on the agent: speck-loop can write provenance
rows itself after each task (see speck-map, "Filling the map automatically"). The
agent then only has to not write tags, which a guard can enforce.

Alternative store: `git notes` (refs/notes/speck) attach data to commits without
changing them and are not pushed by default. But notes follow commits, and a
squash merge upstream drops them, so they suit the commit-to-task link only, not
the map itself.

## What is left: a guard

`speck-clean --check` scans the branch diff against upstream and fails on:

- `speck/`, `speck.toml`, `.speck/`, speck lines in AGENTS.md or CLAUDE.md;
- spec IDs in comments, docstrings, `# WHY:` lines and test names;
- spec IDs in commit messages.

## If we strip instead of guard

- Move each tag into the map first, so cleaning loses no link. Then clean is
  "tags to map" and a reverse command is "map to tags": a round trip.
- Stripping can break code (an emptied docstring, a dangling comment). Run the
  tests after.
- The map hash must ignore speck comments, or stripping marks every row stale.

## Open questions

- Overlay location: a folder inside the code repo hidden by `.git/info/exclude`
  (with its own nested git repo), a sibling folder, or a jj workspace?
- Config discovery: an environment variable, or a config file inside the overlay?
- Map mode: how do the skills (speck-coder, speck-loop) switch from writing tags to
  writing map rows?
- Guard or strip: is `speck-clean --check` enough, or do we also need a command
  that moves tags into the map?
- Agent instructions are artifacts too: where do speck's AGENTS.md lines and skills
  live (`CLAUDE.local.md`, user-level settings)?
- Commit messages: who keeps spec IDs out of them, and is the commit-to-task link
  kept in `git notes` or in the overlay?
- Tests you write with speck merge upstream: their `verifies` links live only in
  the map. Enough?

## Gaps

- speck reads `speck.toml` only from the repo root, and that file is itself an
  artifact. The overlay needs another way to find its config (an environment
  variable, or config inside the overlay folder).
- The local spec drifts as upstream moves: the same update problem as speck-adopt.
