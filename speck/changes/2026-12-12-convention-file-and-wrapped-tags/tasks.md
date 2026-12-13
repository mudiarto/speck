# Tasks: Convention file and wrapped tags

Work top to bottom: data, then logic, then interface. Tag every module with
`implements: <ID>@<rev>` and every test with `# verifies: <ID>@<rev>`; run `speck check` at the end.

## Design
- [x] DES-PARSER, DES-RULES, DES-SCAFFOLD: wrapped tags and the convention file (REQ-CHECK-012, REQ-CHANGE-004.6)

## Data
- [x] `model.py`: `Repo.wrapped_tags`
- [x] `parse.py`: `find_wrapped_tags`, filled by `build_repo` (REQ-CHECK-012)

## Logic
- [x] `rules.py`: `wrapped-tag` warning (REQ-CHECK-012)
- [x] `scaffold.py`: a convention joins its area's existing file (REQ-CHANGE-004.6)

## Tests
- [x] REQ-CHECK-012.1, REQ-CHECK-012.2, REQ-CHANGE-004.6; pins on REQ-CHANGE-004 moved to rev 3
