"""Tests for new items, init and impact tasks.

implements: DES-SCAFFOLD
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from conftest import TASK_SPEC, MakeRepo, load
from speck.cli import EXIT_FAILURE, EXIT_OK, run_app
from speck.commands import accept
from speck.config import FORMAT, LEGACY_FORMAT, Config, load_config, parse_config
from speck.queries import ImpactEntry
from speck.scaffold import (
    SKIP,
    apply_writes,
    plan_impact_tasks,
    plan_init,
    plan_new_adr,
    plan_new_change,
    plan_new_convention,
    plan_new_design,
    plan_new_goal,
    plan_new_requirement,
)
from test_progress import AGENT_ADR, DRAFT_REQUIREMENT, OPEN_ADR, change_proposal

TWO_REQUIREMENTS = TASK_SPEC.replace("REQ-TASK-007", "REQ-TASK-002")


def test_next_requirement_number(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-004.1@3
    root = make_repo({"speck/specs/tasks.md": TWO_REQUIREMENTS})
    apply_writes(root, plan_new_requirement(load(root), Config(), "TASK", "Recurring tasks", None))
    assert "### REQ-TASK-003: Recurring tasks" in (root / "speck/specs/tasks.md").read_text()


def test_next_goal_number(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-004.3@3
    root = make_repo({"speck/product/vision.md": "# Vision\n\n## Goals\n\n### GOAL-001: A\n`status: active`\n"})
    apply_writes(root, plan_new_goal(load(root), Config(), "Fast feedback"))
    assert "### GOAL-002: Fast feedback" in (root / "speck/product/vision.md").read_text()


def test_next_decision_number(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-004.2@3
    root = make_repo(
        {
            "speck/decisions/adr-0001-a.md": "---\nid: ADR-0001\n---\n# A\n",
            "speck/decisions/adr-0002-b.md": "---\nid: ADR-0002\n---\n# B\n",
        }
    )
    done = apply_writes(root, plan_new_adr(load(root), Config(), "Sync strategy", date(2026, 12, 1)))
    assert done[0].path == "speck/decisions/adr-0003-sync-strategy.md"
    assert "status: open" in (root / done[0].path).read_text()


def test_design_id_from_its_title(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-004.4@3
    root = make_repo({})
    done = apply_writes(root, plan_new_design(Config(), "Domain model"))
    assert done[0].path == "speck/architecture/components/domain-model.md"
    assert "id: DES-DOMAIN_MODEL" in (root / done[0].path).read_text()


def test_change_id_ends_in_its_date(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-004.5@3
    root = make_repo({})
    done = apply_writes(root, plan_new_change(Config(), "Late completion", date(2026, 12, 10)))
    assert done[0].path == "speck/changes/2026-12-10-late-completion/proposal.md"
    assert "id: CHG-LATE_COMPLETION-20261210" in (root / done[0].path).read_text()


def test_convention_joins_its_area_file(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-004.6@3
    coding = "# Coding\n\n### CONV-CODE-001: Layers\n`status: active`\n\nRule.\n"
    root = make_repo({"speck/conventions/coding.md": coding})
    done = apply_writes(root, plan_new_convention(load(root), Config(), "CODE", "Small functions"))
    assert [write.path for write in done] == ["speck/conventions/coding.md"]
    assert "### CONV-CODE-002: Small functions" in (root / "speck/conventions/coding.md").read_text()
    assert not (root / "speck/conventions/code.md").exists()


def test_title_must_start_with_a_letter() -> None:
    # verifies: REQ-CHANGE-004.5@3
    with pytest.raises(ValueError, match="start with a letter"):
        plan_new_change(Config(), "2fa login", date(2026, 12, 10))


def test_impact_tasks_are_appended(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-003.1@1
    root = make_repo({"speck/changes/x/tasks.md": "# Tasks\n"})
    entry = ImpactEntry("tests/test_a.py", 3, "verifies", "REQ-TASK-007.2", 3, 4, "stale-pin", "test")
    apply_writes(root, plan_impact_tasks("speck/changes/x/tasks.md", [entry], date(2026, 12, 10)))
    text = (root / "speck/changes/x/tasks.md").read_text()
    assert "## Impact (2026-12-10)" in text and "- [ ] [test] `tests/test_a.py:3`" in text


def test_init_keeps_existing_files(make_repo: MakeRepo) -> None:
    # verifies: REQ-CHANGE-005.1@1
    root = make_repo({"AGENTS.md": "mine\n"})
    done = apply_writes(root, plan_init(root, Config()))
    assert (root / "AGENTS.md").read_text() == "mine\n"
    assert next(write for write in done if write.path == "AGENTS.md").action == SKIP
    assert (root / "speck/product/vision.md").is_file() and (root / "speck.toml").is_file()
    # WHY: Claude Code reads CLAUDE.md, so it must import AGENTS.md (REQ-CHANGE-005).
    assert (root / "CLAUDE.md").read_text() == "@AGENTS.md\n"


def test_accept_turns_draft_active(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-004.1@2
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC + DRAFT_REQUIREMENT})
    before = (root / "speck/specs/tasks.md").read_text()
    assert run_app(accept.app, ["REQ-TASK-008", "--root", str(root)]) == EXIT_OK
    after = (root / "speck/specs/tasks.md").read_text()
    assert after == before.replace("`status: draft`", "`status: active`")
    assert load(root).item("REQ-TASK-008").status == "active"  # pyrefly: ignore[missing-attribute]  # WHY: a missing item makes the test fail either way


def test_accepting_draft_scenario_raises_requirement_rev(
    make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: REQ-LOOP-004.3@2
    spec = TASK_SPEC + "\n#### REQ-TASK-007.3: Holidays\n`status: draft`\n- GIVEN a holiday\n"
    root = make_repo({"speck/specs/tasks.md": spec})
    assert run_app(accept.app, ["REQ-TASK-007.3", "--root", str(root)]) == EXIT_OK
    repo = load(root)
    assert repo.item("REQ-TASK-007.3").status == "active" and repo.item("REQ-TASK-007").rev == 5  # pyrefly: ignore[missing-attribute]  # WHY: a missing item makes the test fail either way
    assert repo.item("REQ-TASK-001").rev == 1  # pyrefly: ignore[missing-attribute]  # WHY: a missing item makes the test fail either way


def test_accept_refuses_non_drafts_and_changes_nothing(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-004.2@2
    root = make_repo({"speck/specs/tasks.md": TASK_SPEC + DRAFT_REQUIREMENT})
    before = (root / "speck/specs/tasks.md").read_text()
    assert run_app(accept.app, ["REQ-TASK-008", "REQ-TASK-001", "--root", str(root)]) == EXIT_FAILURE
    assert (root / "speck/specs/tasks.md").read_text() == before
    assert "REQ-TASK-001" in capsys.readouterr().err


def test_personal_coding_conventions_replace_the_starter(
    make_repo: MakeRepo, tmp_path_factory: pytest.TempPathFactory
) -> None:
    # verifies: REQ-CHANGE-006.1@1
    personal = tmp_path_factory.mktemp("personal")
    (personal / "init").mkdir()
    (personal / "init/coding.md").write_text("# Coding\n\n### CONV-CODE-001: Pure logic\n")
    root = make_repo({"README.md": "app\n"})
    apply_writes(root, plan_init(root, Config(template_dir=str(personal))))
    assert "CONV-CODE-001: Pure logic" in (root / "speck/conventions/coding.md").read_text()
    assert "Agent guide" in (root / "AGENTS.md").read_text()  # WHY: files without a personal copy stay built-in


def test_no_personal_folder_uses_built_in_starters(
    make_repo: MakeRepo, tmp_path_factory: pytest.TempPathFactory
) -> None:
    # verifies: REQ-CHANGE-006.2@1
    missing = tmp_path_factory.mktemp("empty") / "does-not-exist"
    root = make_repo({"README.md": "app\n"})
    apply_writes(root, plan_init(root, Config(template_dir=str(missing))))
    assert "CONV-CODE-001: Code links to the spec" in (root / "speck/conventions/coding.md").read_text()


def test_accept_confirms_an_agent_decision(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-004.4@2
    root = make_repo({"speck/decisions/adr-0005-cache.md": AGENT_ADR})
    path = root / "speck/decisions/adr-0005-cache.md"
    before = path.read_text()
    assert run_app(accept.app, ["ADR-0005", "--root", str(root)]) == EXIT_OK
    assert path.read_text() == before.replace("decided-by: agent", "decided-by: user")
    assert load(root).item("ADR-0005").status == "accepted"  # pyrefly: ignore[missing-attribute]  # WHY: a missing item makes the test fail either way


def test_accept_refuses_an_open_decision(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-004.2@2
    root = make_repo({"speck/decisions/adr-0002-weekday.md": OPEN_ADR})
    before = (root / "speck/decisions/adr-0002-weekday.md").read_text()
    assert run_app(accept.app, ["ADR-0002", "--root", str(root)]) == EXIT_FAILURE
    assert (root / "speck/decisions/adr-0002-weekday.md").read_text() == before
    assert "writing its Decision" in capsys.readouterr().err


def test_accept_approves_a_draft_change(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-004.5@2
    change_id = "CHG-LATE_COMPLETION-20261125"
    # WHY a trailing comment: approving must change only the value (QUAL-003).
    proposal = change_proposal(change_id, "draft   # draft | approved | done")
    root = make_repo({"speck/changes/2026-11-25-late-completion/proposal.md": proposal})
    path = root / "speck/changes/2026-11-25-late-completion/proposal.md"
    before = path.read_text()
    assert run_app(accept.app, [change_id, "--root", str(root)]) == EXIT_OK
    assert path.read_text() == before.replace("status: draft ", "status: approved ")


def test_format_from_speck_toml() -> None:
    # verifies: REQ-PARSE-009.1@1
    assert parse_config('[speck]\nformat = "0.2"\n').format == "0.2"


def test_no_speck_toml_means_format_0_1(tmp_path: Path) -> None:
    # verifies: REQ-PARSE-009.2@1
    assert load_config(tmp_path).format == LEGACY_FORMAT == "0.1"


def test_format_must_be_a_version_string() -> None:
    # verifies: REQ-PARSE-009.1@1
    for bad in ("format = 0.2", 'format = "two"', 'format = "1"'):
        with pytest.raises(ValueError, match="format"):
            parse_config(f"[speck]\n{bad}\n")


def test_init_writes_the_current_format(make_repo: MakeRepo) -> None:
    # verifies: REQ-PARSE-009.3@1
    root = make_repo({})
    apply_writes(root, plan_init(root, Config()))
    assert load_config(root).format == FORMAT
