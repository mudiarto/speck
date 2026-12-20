"""Tests for the integrity rules.

implements: DES-RULES
"""

from __future__ import annotations

from conftest import IMPLEMENTS, STORE_DESIGN, TASK_SPEC, VERIFIES, MakeRepo, load
from speck.model import Finding, Level
from speck.rules import check, check_failed


def rules_of(findings: list[Finding], rule: str) -> list[Finding]:
    """Keep only the findings raised by ``rule``."""
    return [finding for finding in findings if finding.rule == rule]


def test_duplicate_requirement_is_an_error(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-001.1@1
    root = make_repo({"speck/specs/a.md": TASK_SPEC, "speck/specs/b.md": "### REQ-TASK-001: Again\n"})
    duplicates = rules_of(check(load(root)), "duplicate-id")
    assert len(duplicates) == 1 and duplicates[0].level is Level.ERROR
    assert "speck/specs/a.md" in duplicates[0].message and "speck/specs/b.md" in duplicates[0].message


def test_typo_in_test_tag_is_dangling(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-002.1@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "tests/test_x.py": f"x = 1\n# {VERIFIES}: REQ-TASK-070.1\n"})
    dangling = rules_of(check(load(root)), "dangling-link")
    assert [(finding.source.path, finding.source.line) for finding in dangling] == [("tests/test_x.py", 2)]


def test_code_implementing_removed_requirement(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-003.1@1
    spec = "### REQ-TASK-002: Old\n`status: removed`\n\n#### REQ-TASK-002.1: x\n- GIVEN x\n"
    root = make_repo({"speck/specs/tasks.md": spec, "src/app/x.py": f"# {IMPLEMENTS}: REQ-TASK-002\n"})
    assert len(rules_of(check(load(root)), "retired-link")) == 1


def test_requirement_without_scenario(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-004.1@1
    root = make_repo({"speck/specs/tasks.md": "### REQ-TASK-001: Bare\n`status: active`\n\nThe system SHALL x.\n"})
    assert [finding.item_id for finding in rules_of(check(load(root)), "no-scenario")] == ["REQ-TASK-001"]


def test_undesigned_requirement_is_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-005.1@1
    findings = check(load(make_repo({"speck/specs/tasks.md": TASK_SPEC})))
    assert {finding.item_id for finding in rules_of(findings, "not-designed")} == {"REQ-TASK-001", "REQ-TASK-007"}
    assert not check_failed(findings, strict=False)


def test_unbuilt_requirement_is_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-017.1@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "src/app/add.py": f"# {IMPLEMENTS}: REQ-TASK-001@1\n"})
    findings = check(load(root))
    unbuilt = rules_of(findings, "not-built")
    assert [(finding.item_id, finding.level) for finding in unbuilt] == [("REQ-TASK-007", Level.WARNING)]
    assert not check_failed(findings, strict=False)


def test_code_naming_a_scenario_builds_its_requirement(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-017.2@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "src/app/store.py": f"# {IMPLEMENTS}: REQ-TASK-007.1@4\n"})
    assert "REQ-TASK-007" not in {finding.item_id for finding in rules_of(check(load(root)), "not-built")}


def test_implements_tag_in_a_test_file_builds_nothing(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-017.3@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "tests/test_store.py": f"# {IMPLEMENTS}: REQ-TASK-007@4\n"})
    assert "REQ-TASK-007" in {finding.item_id for finding in rules_of(check(load(root)), "not-built")}


def test_draft_requirement_is_not_owed_code(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-017.4@1
    spec = TASK_SPEC + "\n### REQ-TASK-008: Holidays\n`status: draft`\n"
    root = make_repo({"speck/specs/tasks.md": spec})
    assert "REQ-TASK-008" not in {finding.item_id for finding in rules_of(check(load(root)), "not-built")}


def test_untested_scenario_is_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-006.1@2
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "tests/test_t.py": f"# {VERIFIES}: REQ-TASK-007.1@4\n"})
    unverified = {finding.item_id for finding in rules_of(check(load(root)), "not-verified")}
    assert "REQ-TASK-007.2" in unverified and "REQ-TASK-007.1" not in unverified


def test_draft_scenario_is_not_owed_a_test(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-006.2@2
    spec = TASK_SPEC + "\n#### REQ-TASK-007.3: Holidays\n`status: draft`\n- GIVEN a holiday\n"
    root = make_repo({"speck/specs/tasks.md": spec})
    unverified = {finding.item_id for finding in rules_of(check(load(root)), "not-verified")}
    assert "REQ-TASK-007.3" not in unverified and "REQ-TASK-007.2" in unverified


def test_accepted_decision_needs_confirmation(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-007.1@1
    adr = "---\nid: ADR-0003\nstatus: accepted\n---\n# X\n\n## Decision\n\nChosen: A.\n"
    findings = rules_of(check(load(make_repo({"speck/decisions/adr-0003-x.md": adr}))), "incomplete-decision")
    assert len(findings) == 1 and "Confirmation" in findings[0].message


def test_stale_pin_on_design(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-008.1@1
    design = STORE_DESIGN.replace("REQ-TASK-007@4", "REQ-TASK-007@3")
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "speck/architecture/components/store.md": design})
    stale = rules_of(check(load(root)), "stale-pin")
    assert len(stale) == 1 and "@3" in stale[0].message and "4" in stale[0].message


def test_scenario_pin_uses_requirement_revision(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-008.2@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "tests/test_t.py": f"# {VERIFIES}: REQ-TASK-007.2@3\n"})
    assert len(rules_of(check(load(root)), "stale-pin")) == 1


def test_clarification_marker_is_info(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-009.1@2
    spec = TASK_SPEC + "\n[NEEDS CLARIFICATION: does lateness shift the series?]\n"
    findings = check(load(make_repo({"speck/specs/tasks.md": spec})))
    markers = rules_of(findings, "needs-clarification")
    assert len(markers) == 1 and markers[0].level is Level.INFO


def test_test_only_case_is_not_a_spec_gap(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-009.2@2
    plan = (
        "---\nid: TP-0001\nstatus: active\n---\n# Plan\n\n"
        "## TP-0001.1: Gap\n- covers: none\n- GIVEN x\n\n"
        "## TP-0001.2: Detail\n- covers: test-only\n- GIVEN y\n"
    )
    gaps = rules_of(check(load(make_repo({"speck/tests/tp-0001-plan.md": plan}))), "spec-gap")
    assert [finding.item_id for finding in gaps] == ["TP-0001.1"]


def test_untraced_module_is_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-010.1@1
    findings = check(load(make_repo({"src/app/util.py": "def helper():\n    return 1\n"})))
    assert [finding.source.path for finding in rules_of(findings, "untraced-code")] == ["src/app/util.py"]


def test_ids_wrapped_onto_the_next_line_are_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-012.1@1
    store = f'"""Store.\n\n{IMPLEMENTS}: REQ-A-001@1,\nREQ-A-002@1\n"""\n'
    findings = rules_of(check(load(make_repo({"src/app/store.py": store}))), "wrapped-tag")
    assert [(finding.source.path, finding.source.line, finding.level) for finding in findings] == [
        ("src/app/store.py", 4, Level.WARNING)
    ]


def test_prose_after_a_tag_is_not_a_wrapped_tag(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-012.2@1
    store = f'"""Store.\n\n{IMPLEMENTS}: REQ-A-001@1\nStores tasks (see REQ-A-002).\n"""\n'
    assert rules_of(check(load(make_repo({"src/app/store.py": store}))), "wrapped-tag") == []


def test_long_tag_with_several_ids_is_a_warning(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-013.1@1
    store = f'"""Store.\n\n{IMPLEMENTS}: REQ-A-001@1, REQ-A-002@1, REQ-A-003@1\n"""\n'
    root = make_repo({"speck.toml": "[speck]\ntag_line_length = 40\n", "src/app/store.py": store})
    findings = rules_of(check(load(root)), "long-tag")
    assert [(finding.source.path, finding.source.line, finding.level) for finding in findings] == [
        ("src/app/store.py", 3, Level.WARNING)
    ]


def test_tag_with_one_id_is_never_long(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-013.2@1
    store = f'"""Store.\n\n{IMPLEMENTS}: REQ-A-001@1\n"""\n'
    root = make_repo({"speck.toml": "[speck]\ntag_line_length = 20\n", "src/app/store.py": store})
    assert rules_of(check(load(root)), "long-tag") == []


def test_no_limit_means_no_long_tag(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-013.3@1
    ids = ", ".join(f"REQ-A-{number:03d}@1" for number in range(1, 25))
    store = f'"""Store.\n\n{IMPLEMENTS}: {ids}\n"""\n'
    assert len(store.splitlines()[2]) > 300
    root = make_repo({"speck.toml": "[speck]\n", "src/app/store.py": store})
    assert rules_of(check(load(root)), "long-tag") == []


def test_repeated_tags_are_read_and_not_wrapped(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-012.2@1
    store = f'"""Store.\n\n{IMPLEMENTS}: REQ-A-001@1\n{IMPLEMENTS}: REQ-A-002@1\n"""\n'
    repo = load(make_repo({"src/app/store.py": store}))
    assert {link.target_id for link in repo.links if link.source.path == "src/app/store.py"} == {
        "REQ-A-001",
        "REQ-A-002",
    }
    assert rules_of(check(repo), "wrapped-tag") == []


def test_strict_mode_fails_on_warnings(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-011.1@1
    findings = check(load(make_repo({"src/app/util.py": "x = 1\n"})))
    assert not check_failed(findings, strict=False)
    assert check_failed(findings, strict=True)


def test_stale_doc_is_a_warning_not_a_stale_pin(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-015.1@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "docs/tasks.md": "<!-- documents: REQ-TASK-007@3 -->\n"})
    findings = check(load(root))
    stale = rules_of(findings, "stale-doc")
    assert len(stale) == 1 and stale[0].level is Level.WARNING and stale[0].source.path == "docs/tasks.md"
    assert "@3" in stale[0].message and "4" in stale[0].message
    assert rules_of(findings, "stale-pin") == []


def test_current_doc_is_not_stale(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHECK-015.2@1
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC, "docs/tasks.md": "<!-- documents: REQ-TASK-007@4 -->\n"})
    assert rules_of(check(load(root)), "stale-doc") == []
