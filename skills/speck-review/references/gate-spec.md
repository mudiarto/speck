# Spec gate standard

Used by speck-review at the `spec` gate, by the reviewing agent and by each
goldfish reviewer as its document standard.

**Question:** is this the right thing to build, and is it written so that a
coder and a tester can act on it without asking?

A spec passes when a competent engineer who has never seen the project can read
the requirements and their scenarios, say what the software will and will not
do, and write a failing test for every scenario.

## 1. Right thing

- Each requirement serves a stated reason: a goal (`serves: GOAL-NNN`), the
  capability's Purpose, or the change's "Why". Flag one with no visible reason.
- The change's "What changes" matches its requirements: nothing promised in the
  proposal is missing, and no requirement appears that the proposal does not
  explain.
- Out of scope is stated where a reader would otherwise assume more.

## 2. Clear promise

- One promise per requirement, in one EARS sentence (`WHEN ... the system SHALL
  ...`, `IF ... THEN ...`, `WHILE ...`, `WHERE ...`).
- No vague words without a measure: fast, easy, user-friendly, robust,
  appropriate, as needed, etc., some.
- Terms are used as the glossary defines them; a new term is defined.
- No `[NEEDS CLARIFICATION]` marker is left in an `active` requirement.

## 3. Scenarios, including the unhappy ones

- Every requirement has at least one GIVEN/WHEN/THEN scenario with concrete
  values and an observable result.
- Negative and edge cases are covered where they apply: invalid or missing
  input, empty state, limits and sizes, duplicates, ordering, time and time
  zones, concurrent use, a dependency that fails or is slow, partial failure.
- Each scenario can become a test as written: no hidden setup, no "works
  correctly", no result that a test cannot observe.

## 4. Security and privacy

- Who may do this? Every action on user data names who is allowed and what
  happens for everyone else.
- Untrusted input (files, network, user text) has a stated limit and a stated
  behaviour when it is malformed.
- Secrets and personal data: where they are stored, shown, logged or sent.
- Abuse: what a careless or hostile user could do with this feature, and
  whether a requirement or a quality requirement (`QUAL-*`) limits it.

## 5. Consistency

- No conflict with another requirement, a quality requirement, an accepted ADR
  or a convention. Name both IDs when there is one.
- No duplicate of an existing requirement under a new ID.
- A changed promise bumps `rev`; a replaced one gets a new ID and the old one is
  superseded (ADR-0003).
- Open ADRs whose `affects` names an item in the change are listed as open
  questions, not silently decided by the text.

## Severity

- **Blocker:** the wrong thing would be built, a scenario cannot be tested, a
  security gap, or a conflict with an accepted decision.
- **Major:** a missing edge case or an unclear term a coder would have to guess.
- **Nit:** wording that is clear enough but could be shorter or plainer.
