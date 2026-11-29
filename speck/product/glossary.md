# Glossary

| Term | Meaning |
| --- | --- |
| Item | Anything with a speck ID: requirement, scenario, quality requirement, decision, design, convention, change, test plan, test case |
| Capability | A named area of behaviour, one spec file (for example `CHECK`) |
| Requirement | One promise to the user, written as an EARS sentence (`REQ-<CAP>-<NNN>`) |
| Derived requirement | A rule a design adds for the code to keep, written inside the design's folder (`DES-<design>.R<n>`), with its own `rev` and a `from` link to what it serves |
| Scenario | A concrete GIVEN/WHEN/THEN example of a requirement (`REQ-<CAP>-<NNN>.<n>`) |
| Revision (`rev`) | Integer on a requirement, bumped when its promise changes |
| Pin | A link that records the revision it was checked against: `REQ-CHECK-001@2` |
| Link | A reference from one file or item to an ID, with a relation such as `satisfies` or `verifies` |
| Stale pin | A pin whose revision is lower than the target's current revision |
| Finding | One problem reported by `speck check`, with a level: error, warning or info |
| Spec gap | A test case with `covers: none`: it checks behaviour no requirement describes |
| pippy | The author's convention for a small command-line tool: one Python file, one job, results on stdout and diagnostics on stderr, `--json`, exit codes 0/1/2, `--dry-run` for changes. speck keeps this interface contract but shares one library between its commands (ADR-0002). The skill that defines it is not part of this repo |
| justlet | The author's convention for a command runner: an executable [just](https://just.systems/) file called by name that groups related commands and runs in the caller's folder (`bin/speck` is one). The skill that defines it is not part of this repo |
