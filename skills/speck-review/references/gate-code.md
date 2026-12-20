# Code gate standard

Used by speck-review at the `code` gate, by the reviewing agent and by each
goldfish reviewer as its document standard. The target is the design brief;
the code is in the reading list. The question is whether the code matches the
brief, not whether the brief is good (that was the design gate).

**Question:** does the code do what the design and the spec say, no more and no
less, and does every part of it say which promise it keeps?

Generic bugs and security problems are covered by Claude Code's built-in
`/code-review` and `/security-review`. This standard covers spec conformance.

## 1. Mechanical (run before reading code)

- `speck check --strict` is clean: no stale pins, no unknown IDs, no untested
  scenario.
- `speck impact <CHG-ID>` lists nothing that is not already a ticked task.
- The project's tests and linters from `AGENTS.md` pass.

## 2. Behaviour

- Each requirement and scenario in the change is met, including the edge and
  error cases the scenarios and contracts name.
- Nothing is built that the spec and design do not ask for: no extra options,
  endpoints, fields or side effects.
- Errors are the ones the contracts name, with the stated behaviour.

## 3. Design conformance

- Data model, field names, invariants and contracts match the design.
- Accepted ADRs are followed; layer order holds (data does not import logic or
  interface).
- `speck/conventions/` are followed. Project conventions win over personal style.

## 4. Traceability

- Every changed module has `implements:` naming its component design, and each function, class or constant that directly delivers
  a spec item names it with the current revision. Helpers need no tag.
- Non-obvious code has a `# WHY:` comment that gives the reason in plain words
  and cites a spec ID.
- Every scenario has a test tagged `# verifies: <ID>@<rev>`, and so does every
  active derived requirement (`DES-XXX-001`, when the repo uses them).
- A boundary-visible choice the code makes (format, limit, timeout, error
  behaviour, ordering, invariant) that no requirement or derived requirement
  names is a finding: propose a derived requirement for it. An implementation
  step gets a `# WHY:` comment instead, never a derived requirement (ADR-0008,
  "Where to stop": could two correct implementations both satisfy it?).

## 5. Tests prove the scenario

- Each test uses the scenario's concrete values and checks its observable
  result, not only that the code runs.
- No test was weakened, skipped or deleted to make the suite pass.

## Severity

- **Blocker:** a requirement or scenario is not met, a failing check, code that
  breaks an accepted ADR, or a test that does not prove its scenario.
- **Major:** unrequested behaviour, a missing `implements:` or `# WHY:`, a
  contract mismatch the tests do not catch.
- **Nit:** naming, comments, small style issues.
