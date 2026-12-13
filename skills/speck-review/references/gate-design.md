# Design gate standard

Used by speck-review at the `design` gate, by the reviewing agent and by each
goldfish reviewer as its document standard.

**Question:** does the design meet every requirement in the change, and can a
coding agent build it from the design brief without guessing?

A design passes when every requirement and scenario in the change is met by a
named part of the design, every part of the design traces up to a requirement
or a decision, and `tasks.md` can be worked top to bottom.

## 1. Coverage, both ways

- Every requirement the change adds or modifies is in some design's
  `satisfies:` at its current revision.
- Every scenario, including its edge cases, is met by a stated behaviour: an
  invariant, a contract's error, or a sentence under Behaviour.
- Nothing in the design lacks a reason: each entity, field, operation and
  derived requirement (`DES-XXX-001`, when the repo uses them) traces up to a
  requirement, a quality requirement or an ADR. Flag design that builds what
  nobody asked for.
- Each derived requirement states what must stay true and why, never how
  (ADR-0008, "Where to stop"). Test: could two different correct
  implementations both satisfy it? If only one fits, it is pseudo code and
  belongs in the code as a `# WHY:` comment. Each one must be testable.
- A choice that shows at a boundary (format, limit, timeout, error behaviour,
  ordering, invariant), a real trade-off someone may revisit, or a rule other
  parts depend on is written down as a derived requirement, not left implicit.

## 2. Data model

- Entities, fields and types are named; each invariant ("always", "never") is
  written down and says which requirement needs it.
- Shared entities are in `speck/architecture/domain-model.md` and agree with it.
- Persistence, identity and lifecycle (create, change, delete) are clear where
  they matter.

## 3. Contracts

- Each operation has inputs, outputs and errors. Every error case a scenario
  names appears as a contract error.
- Names are consistent with the domain model and the glossary.
- No implementation detail that would lock the coder in without a reason.

## 4. Decisions and conventions

- Accepted ADRs are followed. A new choice (library, storage, component, data
  format) has its own ADR, or an open one.
- `speck/conventions/` are followed, including layer order: data, then logic,
  then interface; lower layers never import higher ones.
- Quality requirements (`QUAL-*`) that apply are addressed: performance,
  reliability, security.

## 5. Security by design

- Trust boundaries are visible: where untrusted input enters, where it is
  validated, and who is allowed to call each operation.
- Secrets are never in code, logs or error messages; personal data is handled
  as the spec says.
- Failure is safe: a failed step leaves data consistent and says what failed.

## 6. The brief (`tasks.md`)

- Tasks are in layer order: data, logic, interface, tests.
- Each task names the IDs it delivers and the design section to follow.
- Each task is small enough for one agent pass and has a way to verify it.
- Every scenario has a test task.
- There is an end-to-end task that uses the project's end-to-end convention
  (`CONV-TEST-*`, ADR-0017). If the project has none, that is an open question
  for `speck-architect`, not something the brief invents.
- If code already exists, the `speck impact` list is in the tasks.

## Severity

- **Blocker:** a requirement or scenario is not met, a contract is missing, an
  accepted ADR is broken, or a coder would have to invent behaviour.
- **Major:** an untraced part, an unclear invariant, a task that is too big, a
  derived requirement that is pseudo code or cannot be tested.
- **Nit:** naming or wording.
