# speck spec

These documents are speck's own specification. speck checks them with itself.

| Folder | Holds | Read it when |
| --- | --- | --- |
| `product/` | Vision and goals (`GOAL-*`), principles, glossary | You need to know why speck exists |
| `specs/` | What speck does today, one file per capability (`REQ-*`) | You change behaviour |
| `architecture/` | Overview, domain model, component designs (`QUAL-*`, `DES-*`, derived `DES-*.R*`) | You change how it is built |
| `decisions/` | ADRs and open decision questions (`ADR-*`) | You want to know why a choice was made |
| `conventions/` | Standing rules for code (`CONV-*`) | Before writing any code |
| `tests/` | Test plans beyond the spec scenarios (`TP-*`) | You fix a bug or add a regression test |
| `changes/` | One folder per change: proposal + tasks (`CHG-*`) | You start or review a change |

## Workflow

1. Write or change the spec first. Bump `rev` when a requirement's promise changes.
2. Record real choices as ADRs; an open question is an ADR with `status: open`.
3. Build in layer order: data model, then logic, then interface.
4. Tag tests with `# verifies: <ID>@<rev>` and run `speck check`.
