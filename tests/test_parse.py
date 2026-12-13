"""Tests for the parser and configuration.

implements: DES-PARSER
"""

from __future__ import annotations

from pathlib import Path

from conftest import IMPLEMENTS, STORE_DESIGN, TASK_SPEC, VERIFIES, MakeRepo, load
from speck.config import Config, load_config
from speck.model import Kind
from speck.parse import parse_markdown

VISION = """
# Vision

## Goals

### GOAL-001: Never forget a chore
`status: active`

Recurring chores come back by themselves.
"""


def test_requirement_heading_defines_item(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-001.1@3
    repo = load(make_repo({"speck/specs/tasks.md": TASK_SPEC}))
    item = repo.item("REQ-TASK-007")
    assert item is not None and item.kind is Kind.REQUIREMENT and item.title == "Recurring tasks"
    assert item.source.path == "speck/specs/tasks.md"


def test_scenario_belongs_to_requirement(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-001.2@3
    repo = load(make_repo({"speck/specs/tasks.md": TASK_SPEC}))
    scenario = repo.item("REQ-TASK-007.2")
    assert scenario is not None and scenario.kind is Kind.SCENARIO and scenario.parent_id == "REQ-TASK-007"


def test_commented_out_requirement_is_ignored() -> None:
    # verifies: REQ-PARSE-001.3@3
    parsed = parse_markdown("s.md", "# Tasks\n\n<!--\n### REQ-TASK-008: Draft idea\n-->\n")
    assert parsed.items == [] and parsed.links == []


def test_one_grammar_for_every_kind() -> None:
    # verifies: REQ-PARSE-001.4@3
    design = "---\nid: DES-DOMAIN_MODEL\n---\n# Domain model\n\n### DES-DOMAIN_MODEL-002: IDs are unique\n"
    proposal = "---\nid: CHG-LATE_COMPLETION-20261210\n---\n# Late completion\n"
    parsed = [*parse_markdown("d.md", design).items, *parse_markdown("p.md", proposal).items]
    items = {item.id: item for item in parsed}
    assert items["DES-DOMAIN_MODEL"].kind is Kind.DESIGN
    assert items["DES-DOMAIN_MODEL-002"].kind is Kind.DERIVED
    assert items["DES-DOMAIN_MODEL-002"].parent_id == "DES-DOMAIN_MODEL"
    assert items["CHG-LATE_COMPLETION-20261210"].kind is Kind.CHANGE


def test_old_shapes_are_not_ids() -> None:
    # verifies: REQ-PARSE-001.5@3
    parsed = parse_markdown("s.md", "### DES-store.R1: Cache expires\n\n### ADR-FOO: Not a decision\n")
    assert parsed.items == [] and parsed.links == []


def test_status_line_sets_status_and_rev() -> None:
    # verifies: REQ-PARSE-002.1@3
    parsed = parse_markdown("s.md", "### REQ-A-001: X\n`status: active` · `rev: 3`\n")
    assert (parsed.items[0].status, parsed.items[0].rev) == ("active", 3)


def test_defaults_without_status_line() -> None:
    # verifies: REQ-PARSE-002.2@3
    parsed = parse_markdown("s.md", "### REQ-A-001: X\n\nThe system SHALL do X.\n")
    assert (parsed.items[0].status, parsed.items[0].rev) == ("active", 1)


def test_draft_scenario_has_draft_status() -> None:
    # verifies: REQ-PARSE-002.4@3
    parsed = parse_markdown("s.md", "### REQ-A-001: X\n\n#### REQ-A-001.1: Case\n`status: draft`\n- GIVEN a\n")
    assert [(item.id, item.status) for item in parsed.items] == [("REQ-A-001", "active"), ("REQ-A-001.1", "draft")]


def test_front_matter_defines_design_with_pinned_link(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-003.1@1
    repo = load(make_repo({"speck/specs/tasks.md": TASK_SPEC, "speck/architecture/components/store.md": STORE_DESIGN}))
    design = repo.item("DES-STORE")
    assert design is not None and design.title == "Task store"
    link = next(link for link in repo.links_from("DES-STORE") if link.target_id == "REQ-TASK-007")
    assert (link.relation, link.pinned_rev) == ("satisfies", 4)


def test_test_tag_with_pin(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-004.1@1
    repo = load(make_repo({"tests/test_store.py": f"# {VERIFIES}: REQ-TASK-007.2@3\n"}))
    link = repo.links[0]
    assert (link.relation, link.target_id, link.pinned_rev, link.source.path) == (
        "verifies",
        "REQ-TASK-007.2",
        3,
        "tests/test_store.py",
    )


def test_several_ids_in_one_tag(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-004.2@1
    repo = load(make_repo({"src/app/store.py": f'"""Store.\n\n{IMPLEMENTS}: REQ-A-001@1, DES-STORE\n"""\n'}))
    assert [(link.relation, link.target_id) for link in repo.links] == [
        ("implements", "REQ-A-001"),
        ("implements", "DES-STORE"),
    ]


def test_missing_config_uses_defaults(tmp_path: Path) -> None:
    # verifies: REQ-PARSE-005.1@1
    config = load_config(tmp_path)
    assert config == Config() and config.spec_dir == "speck" and config.code_globs == ("src/**/*.py",)


def test_plain_mention_is_recorded() -> None:
    # verifies: REQ-PARSE-007.1@2
    parsed = parse_markdown("s.md", "### REQ-A-001: X\n\nThis follows ADR-0002.\n")
    assert [(link.relation, link.source_id, link.target_id) for link in parsed.links] == [
        ("mentions", "REQ-A-001", "ADR-0002"),
    ]


def test_inline_code_ids_are_examples() -> None:
    # verifies: REQ-PARSE-007.2@2
    parsed = parse_markdown("s.md", "# Notes\n\nfor example `REQ-TASK-007`\n")
    assert parsed.links == []


def test_ids_in_html_comments_are_notes() -> None:
    # verifies: REQ-PARSE-007.3@2
    parsed = parse_markdown("s.md", "### REQ-A-001: X\n\nText <!-- revisit REQ-TASK-009 later --> here.\n")
    assert [link.target_id for link in parsed.links] == []


def test_headings_in_fenced_code_are_ignored() -> None:
    # verifies: TP-0001.1
    parsed = parse_markdown("s.md", "# Doc\n\n```markdown\n### REQ-X-001: Example\n```\n")
    assert parsed.items == []


def test_front_matter_comments_are_stripped() -> None:
    # verifies: TP-0001.2
    parsed = parse_markdown("d.md", "---\nid: ADR-0001\nstatus: open   # open | accepted\n---\n# Q\n")
    assert parsed.items[0].status == "open"


def test_scenario_bullets_are_not_metadata() -> None:
    # verifies: TP-0001.3
    parsed = parse_markdown("s.md", "#### REQ-A-001.1: Case\n- GIVEN a task: x\n- given: y\n")
    assert parsed.items[0].fields == {}


def test_longer_fence_holds_shorter_one() -> None:
    # verifies: TP-0001.4
    text = "# Doc\n\n````markdown\n```\n````\n\n### REQ-X-002: After the fence\n"
    parsed = parse_markdown("s.md", text)
    assert [(item.id, item.source.line) for item in parsed.items] == [("REQ-X-002", 7)]


def test_indented_code_is_not_prose() -> None:
    # verifies: TP-0001.5
    parsed = parse_markdown("s.md", "# Doc\n\nSome text.\n\n    see REQ-X-003\n")
    assert parsed.links == []


def test_goal_heading_defines_goal(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-008.1@1
    repo = load(make_repo({"speck/product/vision.md": VISION}))
    goal = repo.item("GOAL-001")
    assert goal is not None and goal.kind is Kind.GOAL and goal.title == "Never forget a chore"


def test_capability_front_matter_serves_goal(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-008.2@1
    spec = TASK_SPEC.replace("capability: TASK\n", "capability: TASK\nserves: [GOAL-001]\n")
    repo = load(make_repo({"speck/specs/tasks.md": spec, "speck/product/vision.md": VISION}))
    link = next(link for link in repo.links if link.relation == "serves")
    assert (link.source.path, link.target_id, link.source_id) == ("speck/specs/tasks.md", "GOAL-001", None)


def test_doc_page_tag_with_pin(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-010.1@1
    repo = load(make_repo({"docs/check.md": "# Check\n<!-- documents: REQ-CHECK-008@1 -->\n"}))
    assert repo.doc_files == ["docs/check.md"]
    assert [(link.relation, link.target_id, link.pinned_rev, link.source.line) for link in repo.links] == [
        ("documents", "REQ-CHECK-008", 1, 2)
    ]


def test_code_tags_in_docs_are_not_read(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-010.2@1
    repo = load(make_repo({"docs/check.md": f"{IMPLEMENTS}: REQ-CHECK-008@1\n"}))
    assert repo.links == []


def test_spec_under_docs_is_not_read_as_docs(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-010.2@1
    root = make_repo({"speck.toml": '[speck]\nspec_dir = "docs/spec"\n', "docs/spec/a.md": "documents: REQ-A-001@1\n"})
    assert load(root).doc_files == []


def test_doc_globs_from_speck_toml(tmp_path: Path) -> None:
    # verifies: REQ-PARSE-010.3@1
    (tmp_path / "speck.toml").write_text('[speck]\ndocs = ["manual/**/*.md"]\n', encoding="utf-8")
    assert load_config(tmp_path).doc_globs == ("manual/**/*.md",)
    assert Config().doc_globs == ("docs/**/*.md",)
