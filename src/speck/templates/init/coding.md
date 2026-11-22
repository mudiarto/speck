# Coding conventions

Standing rules for code. Each one should come from a decision (`from: ADR-NNNN`).

### CONV-CODE-001: Code links to the spec
`status: active` · `check: speck check --strict`

Every code module SHALL carry an `implements:` tag naming the design and
requirements it delivers, every test SHALL carry a `verifies:` tag naming the
scenario it proves, and code whose reason is not obvious SHALL have a `# WHY:`
comment that gives the reason in plain words and then cites the spec ID.
Why: the spec is what people review; the tags let anyone trace code back to it.
