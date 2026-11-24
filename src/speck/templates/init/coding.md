# Coding conventions

Standing rules for code. Each one should come from a decision (`from: ADR-NNNN`).

### CONV-CODE-001: Code links to the spec
`status: active` | `check: speck check --strict`

Every code module SHALL carry an `implements:` tag naming the design and
requirements it delivers, and every test SHALL carry a `verifies:` tag naming the
scenario it proves. Code whose reason is not obvious SHALL have a `# WHY:` comment
in two or three plain lines: what the code does, why it is needed, and the spec ID
that explains it when one exists.
Why: the spec is what people review; the tags let anyone trace code back to it, and
the comment says what and why so the code is readable without opening the spec.

### CONV-CODE-002: Code is correct and safe
`status: active` · `check: review`

Code SHALL do what the requirement says, no more and no less, and SHALL be checked
by a test that names the scenario it proves. Input from users, files, the network or
the environment SHALL be validated where it enters the system. Errors SHALL be
handled or reported with a clear message; they SHALL NOT be swallowed silently.
Secrets SHALL NOT be written into code or the spec. When the requirement is unclear
or the code and spec disagree, stop and ask; do not guess.
Why: a passing check only proves the code matches the spec, so the code must also be
right, and unclear points are cheaper to settle before the code exists.
