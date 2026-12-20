"""Tests for derived requirements: design-level rules with their own revision.

implements: DES-PARSER, DES-QUERIES, DES-RULES, DES-SCAFFOLD
"""

from __future__ import annotations

from conftest import IMPLEMENTS, TASK_SPEC, VERIFIES, load
from speck.cli import EXIT_FAILURE, EXIT_OK, run_app
from speck.commands import new, trace
from speck.config import Config
from speck.model import Kind, Level
from speck.parse import parse_markdown
from speck.progress import inbox
from speck.queries import context, impact
from speck.rules import check
from speck.scaffold import apply_writes, plan_accept, plan_new_derived, plan_new_design

STORE_PATH = "speck/architecture/components/store.md"
MODELS_PATH = "speck/architecture/components/store/models.md"


def store_design(*derived_blocks: str) -> str:
    """A design file for ``DES-STORE`` followed by the given derived requirement blocks."""
    header = "---\nid: DES-STORE\nstatus: active\nsatisfies: [REQ-TASK-001@1, REQ-TASK-007@4]\n---\n# Task store\n"
    return header + "".join(f"\n{block}\n" for block in derived_blocks)


def derived(item_id: str, title: str, status_line: str = "`status: active` | `rev: 1` | `from: REQ-TASK-007`") -> str:
    return f"### {item_id}: {title}\n{status_line}\n\nA rule.\n"


R1 = derived("DES-STORE-001", "Cache expires after 5 minutes")


def rules_of(findings, rule):
    return [finding for finding in findings if finding.rule == rule]


def read_from(root):
    return lambda path: (root / path).read_text()


# =============================================================================
# REQ-DERIVED-001: headings
# =============================================================================


def test_derived_in_design_index(make_repo):
    # verifies: REQ-DERIVED-001.1@2
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R1)})
    item = load(root).item("DES-STORE-001")
    assert item is not None
    assert (item.kind, item.parent_id, item.title) == (Kind.DERIVED, "DES-STORE", "Cache expires after 5 minutes")


def test_derived_in_another_file_of_the_folder(make_repo):
    # verifies: REQ-DERIVED-001.2@2
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(R1),
            MODELS_PATH: "# Models\n\n" + derived("DES-STORE-004", "Task IDs are case-insensitive"),
        }
    )
    item = load(root).item("DES-STORE-004")
    assert item is not None and (item.kind, item.parent_id, item.source.path) == (
        Kind.DERIVED,
        "DES-STORE",
        MODELS_PATH,
    )


def test_derived_mention_is_not_a_design_mention(make_repo):
    # verifies: REQ-DERIVED-001.3@2
    # verifies: DES-MODEL-001@1
    parsed = parse_markdown("s.md", "### REQ-TASK-007: Recurring\n\nThis follows DES-STORE-001.\n")
    assert [(link.relation, link.target_id) for link in parsed.links] == [("mentions", "DES-STORE-001")]


def test_derived_pinned_in_code(make_repo):
    # verifies: REQ-DERIVED-001.4@2
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(R1),
            "src/store.py": f'"""{IMPLEMENTS}: DES-STORE-001@2"""\n',
        }
    )
    links = [link for link in load(root).links if link.source.path == "src/store.py"]
    assert [(link.relation, link.target_id, link.pinned_rev) for link in links] == [("implements", "DES-STORE-001", 2)]


# =============================================================================
# REQ-DERIVED-002: metadata and revision
# =============================================================================


def test_derived_status_line(make_repo):
    # verifies: REQ-DERIVED-002.1@1
    block = derived("DES-STORE-001", "Cache", "`status: active` · `rev: 2` · `from: REQ-TASK-007`")
    repo = load(make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(block)}))
    item = repo.item("DES-STORE-001")
    assert item is not None and (item.status, item.rev) == ("active", 2)
    assert [(link.relation, link.target_id) for link in repo.links_from("DES-STORE-001")] == [("from", "REQ-TASK-007")]


def test_revised_derived_makes_code_pin_stale(make_repo):
    # verifies: REQ-DERIVED-002.2@1
    block = derived("DES-STORE-001", "Cache", "`status: active` | `rev: 3` | `from: REQ-TASK-007`")
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(block),
            "src/store.py": f"# {IMPLEMENTS}: DES-STORE-001@2\n",
        }
    )
    stale = rules_of(check(load(root)), "stale-pin")
    assert len(stale) == 1 and "@2" in stale[0].message and "revision is 3" in stale[0].message


def test_impact_of_changed_derived(make_repo):
    # verifies: REQ-DERIVED-002.3@1
    block = derived("DES-STORE-001", "Cache", "`status: active` | `rev: 3` | `from: REQ-TASK-007`")
    change = "---\nid: CHG-CACHE-20261210\nstatus: draft\nmodifies: [DES-STORE-001]\n---\n# Cache\n"
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(block),
            "speck/changes/2026-12-10-cache/proposal.md": change,
            "tests/test_store.py": f"# {VERIFIES}: DES-STORE-001@2\n",
        }
    )
    entries = impact(load(root), "CHG-CACHE-20261210", Config())
    assert entries is not None
    assert [(entry.path, entry.reason) for entry in entries] == [("tests/test_store.py", "stale-pin")]


# =============================================================================
# REQ-DERIVED-003 and REQ-DERIVED-004: traced up, owned by a design
# =============================================================================


def untraced_ids(status_line: str, make_repo) -> list[str | None]:
    block = derived("DES-STORE-002", "Writes are atomic", status_line)
    adr = "---\nid: ADR-0003\nstatus: accepted\n---\n# Pins\n## Decision\nx\n## Confirmation\ny\n"
    goal = "# Vision\n\n### GOAL-001: Plain text\n`status: active`\n"
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(block),
            "speck/decisions/adr-0003-pins.md": adr,
            "speck/product/vision.md": goal,
        }
    )
    return [finding.item_id for finding in rules_of(check(load(root)), "untraced-derived")]


def test_derived_without_origin_is_an_error(make_repo):
    # verifies: REQ-DERIVED-003.1@1
    findings = untraced_ids("`status: active` | `rev: 1`", make_repo)
    assert findings == ["DES-STORE-002"]


def test_goal_is_not_an_origin(make_repo):
    # verifies: REQ-DERIVED-003.2@1
    assert untraced_ids("`status: active` | `from: GOAL-001`", make_repo) == ["DES-STORE-002"]


def test_decision_is_an_origin(make_repo):
    # verifies: REQ-DERIVED-003.3@1
    assert untraced_ids("`status: active` | `from: ADR-0003`", make_repo) == []


def test_derived_of_missing_design(make_repo):
    # verifies: REQ-DERIVED-004.1@1
    cache = "# Notes\n\n" + derived("DES-CACHE-001", "Evict oldest first")
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "speck/architecture/components/notes.md": cache})
    orphans = rules_of(check(load(root)), "orphan-derived")
    assert [(finding.item_id, finding.level, finding.source.line) for finding in orphans] == [
        ("DES-CACHE-001", Level.ERROR, 3)
    ]


# =============================================================================
# REQ-DERIVED-005 and REQ-DERIVED-006: built and verified
# =============================================================================


def test_unbuilt_derived_is_a_warning(make_repo):
    # verifies: REQ-DERIVED-005.1@1
    tasks_code = f"# {IMPLEMENTS}: REQ-TASK-001@1, REQ-TASK-007@4\n"  # so only the derived one is unbuilt
    files = {"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R1), "src/app/tasks.py": tasks_code}
    findings = check(load(make_repo(files)))
    assert [(finding.item_id, finding.level) for finding in rules_of(findings, "not-built")] == [
        ("DES-STORE-001", Level.WARNING)
    ]


def test_unverified_derived_is_a_warning(make_repo):
    # verifies: REQ-DERIVED-006.1@1
    findings = check(load(make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R1)})))
    assert "DES-STORE-001" in {finding.item_id for finding in rules_of(findings, "not-verified")}


def test_draft_derived_is_not_owed_a_test(make_repo):
    # verifies: REQ-DERIVED-006.2@1
    draft = derived("DES-STORE-005", "Retry", "`status: draft` | `from: REQ-TASK-007`")
    findings = check(load(make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(draft)})))
    assert "DES-STORE-005" not in {finding.item_id for finding in rules_of(findings, "not-verified")}


# =============================================================================
# REQ-DERIVED-007: replaced, never renumbered
# =============================================================================


def test_code_on_superseded_derived_names_replacement(make_repo):
    # verifies: REQ-DERIVED-007.1@1
    old = derived("DES-STORE-001", "Cache 5 min", "`status: superseded` | `superseded-by: DES-STORE-003`")
    new_rule = derived("DES-STORE-003", "Cache 10 min")
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(old, new_rule),
            "src/store.py": f"# {IMPLEMENTS}: DES-STORE-001@2\n",
        }
    )
    retired = rules_of(check(load(root)), "retired-link")
    assert len(retired) == 1 and retired[0].source.path == "src/store.py"
    assert "DES-STORE-001" in retired[0].message and "DES-STORE-003" in retired[0].message


def test_superseded_derived_without_replacement(make_repo):
    # verifies: REQ-DERIVED-007.2@1
    old = derived("DES-STORE-001", "Cache", "`status: superseded`")
    findings = check(load(make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(old)})))
    assert [finding.item_id for finding in rules_of(findings, "incomplete-supersede")] == ["DES-STORE-001"]


# =============================================================================
# REQ-DERIVED-008: promotion candidates
# =============================================================================


def api_design(body: str) -> str:
    return "---\nid: DES-API\nstatus: active\n---\n# API\n\n" + body


def test_rule_used_by_another_design_is_a_candidate(make_repo):
    # verifies: REQ-DERIVED-008.1@1
    api_rule = "### DES-API-002: Responses are cached\n`status: active` | `from: REQ-TASK-007`\n\nUses DES-STORE-001.\n"
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(R1),
            "speck/architecture/components/api.md": api_design(api_rule),
        }
    )
    findings = check(load(root))
    candidates = rules_of(findings, "promote-candidate")
    assert [(finding.item_id, finding.level) for finding in candidates] == [("DES-STORE-001", Level.INFO)]
    assert "DES-API-002" in candidates[0].message


def test_links_inside_own_design_are_not_sharing(make_repo):
    # verifies: REQ-DERIVED-008.2@1
    store = store_design(R1, derived("DES-STORE-002", "Writes", "`status: active` | `from: REQ-TASK-007`")).replace(
        "# Task store\n", "# Task store\n\nSee DES-STORE-001.\n"
    )
    store += "\nAlso DES-STORE-001.\n"
    findings = check(load(make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store})))
    assert rules_of(findings, "promote-candidate") == []


def test_only_spec_promises_count_as_sharing(make_repo):
    # verifies: DES-RULES-001@1
    adr = "---\nid: ADR-0001\nstatus: open\n---\n# Cache\n\nShould DES-STORE-001 change?\n"
    change = "---\nid: CHG-CACHE-20261210\nstatus: draft\nmodifies: [DES-STORE-001]\n---\n# Cache\n"
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(R1),
            "speck/decisions/adr-0001-cache.md": adr,
            "speck/changes/2026-12-10-cache/proposal.md": change,
        }
    )
    assert rules_of(check(load(root)), "promote-candidate") == []


# =============================================================================
# REQ-DERIVED-009: trace and context
# =============================================================================


def test_trace_lists_children_across_files(make_repo, capsys):
    # verifies: REQ-DERIVED-009.1@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(R1),
            MODELS_PATH: "# Models\n\n" + derived("DES-STORE-004", "Task IDs are case-insensitive"),
        }
    )
    exit_code = run_app(trace.app, ["DES-STORE", "--root", str(root)])
    out = capsys.readouterr().out
    assert exit_code == EXIT_OK and "DES-STORE-001" in out and "DES-STORE-004" in out


def test_context_includes_origin_once(make_repo):
    # verifies: REQ-DERIVED-009.2@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R1)})
    markdown = context(load(root), ["DES-STORE-001"], read_from(root))
    assert markdown.count("### DES-STORE-001:") == 1
    assert markdown.count("### REQ-TASK-007:") == 1
    assert "REQ-TASK-001:" not in markdown


# =============================================================================
# REQ-DERIVED-010: drafts wait for the user
# =============================================================================


R5_DRAFT = derived("DES-STORE-005", "Retry on lock", "`status: draft` | `rev: 1` | `from: REQ-TASK-007`")


def test_draft_derived_in_inbox(make_repo):
    # verifies: REQ-DERIVED-010.1@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R5_DRAFT)})
    found = {entry.item_id: entry for entry in inbox(load(root), read_from(root))}
    assert found["DES-STORE-005"].kind == "draft" and found["DES-STORE-005"].source.path == STORE_PATH


def test_accept_draft_derived(make_repo):
    # verifies: REQ-DERIVED-010.2@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R5_DRAFT)})
    before = (root / STORE_PATH).read_text()
    writes, refusals = plan_accept(load(root), read_from(root), ["DES-STORE-005"])
    assert refusals == []
    apply_writes(root, writes)
    after = (root / STORE_PATH).read_text()
    assert after == before.replace("`status: draft`", "`status: active`")


# =============================================================================
# REQ-DERIVED-011 and REQ-DERIVED-012: scaffolding
# =============================================================================


def test_next_derived_number_counts_every_file(make_repo):
    # verifies: REQ-DERIVED-011.1@2
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(R1),
            MODELS_PATH: "# Models\n\n" + derived("DES-STORE-004", "Task IDs are case-insensitive"),
        }
    )
    writes, refusal = plan_new_derived(load(root), Config(), "DES-STORE", "Writes are atomic")
    assert refusal is None
    apply_writes(root, writes)
    text = (root / STORE_PATH).read_text()
    assert "### DES-STORE-005: Writes are atomic\n`status: active` | `rev: 1` | `from: `" in text


def test_removed_derived_numbers_are_not_reused(make_repo):
    # verifies: REQ-DERIVED-011.2@2
    removed = derived("DES-STORE-005", "Old", "`status: removed`")
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, STORE_PATH: store_design(R1, removed)})
    writes, _refusal = plan_new_derived(load(root), Config(), "DES-STORE", "Retry on lock")
    assert [write.item_id for write in writes] == ["DES-STORE-006"]


def test_unknown_design_gets_no_derived(make_repo, capsys):
    # verifies: DES-SCAFFOLD-001@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    before = sorted(path.name for path in root.rglob("*"))
    exit_code = run_app(new.app, ["derived", "DES-NOPE", "Some rule", "--root", str(root)])
    captured = capsys.readouterr()
    assert exit_code == EXIT_FAILURE and captured.out == "" and "DES-NOPE" in captured.err
    assert sorted(path.name for path in root.rglob("*")) == before


def test_new_design_is_one_file(make_repo):
    # verifies: REQ-DERIVED-012.1@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC})
    apply_writes(root, plan_new_design(Config(), "Store"))
    components = root / "speck/architecture/components"
    assert (components / "store.md").read_text().startswith("---\nid: DES-STORE\n")
    assert not (components / "store").exists()


def test_extra_file_in_design_folder_is_traced(make_repo, capsys):
    # verifies: REQ-DERIVED-012.2@1
    root = make_repo(
        {
            "speck/specs/tasks.md": TASK_SPEC,
            STORE_PATH: store_design(),
            MODELS_PATH: "# Models\n\n" + derived("DES-STORE-004", "Task IDs are case-insensitive"),
        }
    )
    run_app(trace.app, ["DES-STORE", "--root", str(root)])
    out = capsys.readouterr().out
    child_line = next(line for line in out.splitlines() if "DES-STORE-004" in line)
    assert "store/models.md" in child_line


def test_raised_rev_is_joined_with_a_pipe(make_repo):
    # verifies: DES-SCAFFOLD-002@1
    spec = TASK_SPEC.replace(
        "### REQ-TASK-001: Add task\n`status: active` · `rev: 1`", "### REQ-TASK-001: Add task\n`status: active`"
    ).replace(
        "#### REQ-TASK-001.1: Title stored\n",
        "#### REQ-TASK-001.2: Empty title\n`status: draft`\n- GIVEN x\n\n#### REQ-TASK-001.1: Title stored\n",
    )
    root = make_repo({"speck/specs/tasks.md": spec})
    writes, refusals = plan_accept(load(root), read_from(root), ["REQ-TASK-001.2"])
    assert refusals == []
    apply_writes(root, writes)
    assert "### REQ-TASK-001: Add task\n`status: active` | `rev: 2`" in (root / "speck/specs/tasks.md").read_text()


def test_any_separator_between_pairs():
    # verifies: REQ-PARSE-002.5@3
    for separator in (" | ", " "):
        parsed = parse_markdown("s.md", f"## REQ-A-001: T\n`status: active`{separator}`rev: 3`\n")
        assert [(item.status, item.rev) for item in parsed.items] == [("active", 3)]
