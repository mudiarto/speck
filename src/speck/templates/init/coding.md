# Coding conventions

Standing rules for code. Each one should come from a decision (`from: ADR-NNNN`).

### CONV-CODE-001: Code links to the spec
`status: active` | `check: speck check --strict`

Every code module SHALL carry an `implements:` tag naming the file's component
design, and every test SHALL carry a `verifies:` tag naming the scenario it proves.

Every public function and class, and every block of complicated logic, SHALL have a
docstring or comment that says in plain words what it does and why it is needed.
Where it directly delivers a spec item, it SHALL also name that item in an
`implements:` tag on its own line. Helpers need no tag, and a block needs one only
when it delivers something different from the function around it. The module tag need
not list those IDs. A module with nothing inside it to tag names its requirements in
the module tag.

```python
def next_free_id(used_numbers: list[int]) -> int:
    """Return the next free requirement number.

    Why: an old link must never point to a new promise.

    implements: REQ-TASK-007@2
    """
    # WHY: use the highest number, not the count, because removed items leave
    # gaps (ADR-0003).
    return max(used_numbers, default=0) + 1
```

A comment MAY name a spec ID in its text to explain a reason, as above. Write it
without `@<rev>`: speck does not track IDs in comment text, so a revision there goes
stale unseen. Use the exact word `implements:` for code that delivers the item, and
never tag an item the code does not deliver.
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
