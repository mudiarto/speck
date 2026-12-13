"""Tests for requirement states, the inbox, tasks and the next work item.

implements: DES-PROGRESS
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import IMPLEMENTS, STORE_DESIGN, TASK_SPEC, VERIFIES, MakeRepo, load
from speck.cli import run_app
from speck.commands import inbox as inbox_command
from speck.commands import next as next_command
from speck.progress import (
    BLOCKED,
    CLOSE_CHANGE,
    DONE,
    NOT_BUILT,
    REVIEW,
    STALE,
    START_CHANGE,
    TASK,
    VERIFIED,
    WAITING,
    WorkItem,
    inbox,
    next_work,
    open_changes,
    requirement_states,
    review_passed,
    summary,
)

OPEN_ADR = """
---
id: ADR-0002
status: open
affects: [REQ-TASK-007]
---
# Which weekday rule?
"""

DRAFT_REQUIREMENT = """
### REQ-TASK-008: Archive tasks
`status: draft` · `rev: 1`

The system SHALL archive done tasks.

#### REQ-TASK-008.1: Archive
- GIVEN a done task
- WHEN a week passes
- THEN it is archived
"""

CODE_FOR_BOTH = f"# {IMPLEMENTS}: REQ-TASK-001@1, REQ-TASK-007@4\n"
TESTS_FOR_BOTH = f"# {VERIFIES}: REQ-TASK-001.1@1\n# {VERIFIES}: REQ-TASK-007.1@4\n# {VERIFIES}: REQ-TASK-007.2@4\n"


def change(tasks: str, status: str = "in-progress") -> dict[str, str]:
    """Files for one open change with the given task list."""
    return {
        "speck/changes/2026-12-01-work/proposal.md": f"---\nid: CHG-WORK-20261201\nstatus: {status}\n---\n# Work\n",
        "speck/changes/2026-12-01-work/tasks.md": tasks,
    }


def built_repo(**extra: str) -> dict[str, str]:
    """TASK_SPEC fully designed, built and verified."""
    files = {
        "speck/specs/tasks.md": TASK_SPEC,
        "speck/architecture/components/store.md": STORE_DESIGN,
        "src/store.py": CODE_FOR_BOTH,
        "tests/test_store.py": TESTS_FOR_BOTH,
    }
    files.update(extra)
    return files


def work_for(root: Path) -> WorkItem:
    """Return the next work item for the repo at ``root``."""
    return next_work(load(root), lambda path: (root / path).read_text())


def test_fully_linked_requirement_is_verified(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-001.1@1
    root = make_repo(built_repo())
    assert requirement_states(load(root))["REQ-TASK-001"] == VERIFIED


def test_designed_requirement_without_code_is_not_built(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-001.2@1
    root = make_repo(built_repo(**{"src/store.py": f"# {IMPLEMENTS}: REQ-TASK-001@1\n"}))
    assert requirement_states(load(root))["REQ-TASK-007"] == NOT_BUILT


def test_old_pin_makes_requirement_stale(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-001.3@1
    tests = TESTS_FOR_BOTH.replace("REQ-TASK-007.1@4", "REQ-TASK-007.1@3")
    root = make_repo(built_repo(**{"tests/test_store.py": tests}))
    assert requirement_states(load(root))["REQ-TASK-007"] == STALE


def test_open_decision_blocks_only_what_it_affects(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-002.1@1
    root = make_repo(built_repo(**{"speck/decisions/adr-0002-weekday.md": OPEN_ADR}))
    states = requirement_states(load(root))
    assert states["REQ-TASK-007"] == BLOCKED and states["REQ-TASK-001"] == VERIFIED


def test_marker_in_scenario_blocks_its_requirement(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-002.2@1
    spec = TASK_SPEC.replace("- THEN the next one is due Monday", "- THEN [NEEDS CLARIFICATION: holidays?]")
    root = make_repo(built_repo(**{"speck/specs/tasks.md": spec}))
    assert requirement_states(load(root))["REQ-TASK-007"] == BLOCKED


def test_questions_list_drafts_and_open_decisions(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-003.1@3
    root = make_repo(
        built_repo(
            **{
                "speck/specs/tasks.md": TASK_SPEC + DRAFT_REQUIREMENT,
                "speck/decisions/adr-0002-weekday.md": OPEN_ADR,
            }
        )
    )
    found = {question.item_id: question for question in inbox(load(root), lambda path: (root / path).read_text())}
    assert found["REQ-TASK-008"].kind == "draft"
    assert found["ADR-0002"].blocks == ("REQ-TASK-007",)


def test_next_skips_blocked_task(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-005.1@1
    tasks = "## Logic\n- [x] done already\n- [ ] weekday rule (REQ-TASK-007)\n- [ ] title check (REQ-TASK-001)\n"
    root = make_repo(built_repo(**{"speck/decisions/adr-0002-weekday.md": OPEN_ADR}, **change(tasks)))
    work = work_for(root)
    assert work.kind == TASK and work.item_ids == ("REQ-TASK-001",)


def test_next_closes_change_with_no_tasks_left(make_repo: MakeRepo) -> None:
    root = make_repo(built_repo(**change("- [x] all done\n")))
    work = work_for(root)
    assert (work.kind, work.change_id) == (CLOSE_CHANGE, "CHG-WORK-20261201")


def test_next_starts_change_for_unbuilt_requirement(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-005.2@1
    root = make_repo(built_repo(**{"src/store.py": f"# {IMPLEMENTS}: REQ-TASK-001@1\n"}))
    work = work_for(root)
    assert work.kind == START_CHANGE and work.item_ids == ("REQ-TASK-007",)


def test_next_is_done_when_everything_is_verified(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-005.3@1
    root = make_repo(built_repo(**change("- [x] all done\n", status="done")))
    assert work_for(root).kind == DONE


def test_next_waits_when_only_questions_are_left(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-005.4@1
    root = make_repo(built_repo(**{"speck/specs/tasks.md": TASK_SPEC + DRAFT_REQUIREMENT}))
    work = work_for(root)
    assert work.kind == WAITING and work.question_count == 1


def test_task_naming_a_draft_waits(make_repo: MakeRepo) -> None:
    tasks = "- [ ] archive (REQ-TASK-008)\n"
    root = make_repo(built_repo(**{"speck/specs/tasks.md": TASK_SPEC + DRAFT_REQUIREMENT}, **change(tasks)))
    assert work_for(root).kind == WAITING


def test_draft_scenario_holds_only_tasks_that_name_it(make_repo: MakeRepo) -> None:
    spec = TASK_SPEC + "\n#### REQ-TASK-007.3: Holidays\n`status: draft`\n- GIVEN a holiday\n"
    tasks = "- [ ] holidays (REQ-TASK-007.3)\n- [ ] weekdays (REQ-TASK-007.2)\n"
    root = make_repo(built_repo(**{"speck/specs/tasks.md": spec}, **change(tasks)))
    work = work_for(root)
    assert work.kind == TASK and work.item_ids == ("REQ-TASK-007.2",)


def test_tasks_inside_code_fences_are_examples(make_repo: MakeRepo) -> None:
    tasks = "```markdown\n- [ ] example (REQ-TASK-001)\n```\n- [x] real\n"
    root = make_repo(built_repo(**change(tasks)))
    assert work_for(root).kind == CLOSE_CHANGE


def test_summary_counts_states(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-006.1@1
    root = make_repo(built_repo(**{"src/store.py": f"# {IMPLEMENTS}: REQ-TASK-001@1\n"}))
    result = summary(load(root), lambda path: (root / path).read_text())
    assert result.states[VERIFIED] == 1 and result.states[NOT_BUILT] == 1
    assert result.question_count == 0 and not result.complete


def gated(root: Path, *gates: str) -> WorkItem:
    """Return the next work item with the given review gates on."""
    return next_work(load(root), lambda path: (root / path).read_text(), gates)


def report(verdict: str) -> dict[str, str]:
    """A design review report with the given verdict."""
    return {"speck/changes/2026-12-01-work/review-design.md": f"---\nverdict: {verdict}\n---\n# Review\n"}


OPEN_TASKS = "- [ ] weekday rule (REQ-TASK-001)\n"


def test_unreviewed_design_gives_review_work(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-012.1@2
    work = gated(make_repo(built_repo(**change(OPEN_TASKS))), "design")
    assert (work.kind, work.change_id, work.gate) == (REVIEW, "CHG-WORK-20261201", "design")
    assert work.describe() == "review CHG-WORK-20261201 gate design"


def test_passed_design_review_lets_tasks_through(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-012.2@2
    assert gated(make_repo(built_repo(**change(OPEN_TASKS), **report("passed"))), "design").kind == TASK


def test_unreviewed_code_gives_review_instead_of_close(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-012.3@2
    work = gated(make_repo(built_repo(**change("- [x] done\n"))), "code")
    assert (work.kind, work.gate) == (REVIEW, "code")


def test_unpassed_verdict_keeps_the_gate_closed(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-012.4@2
    root = make_repo(built_repo(**change(OPEN_TASKS), **report("needs-answers")))
    assert gated(root, "design").kind == REVIEW


def test_no_gates_keeps_todays_behaviour(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-012.5@2
    assert work_for(make_repo(built_repo(**change(OPEN_TASKS)))).kind == TASK


def test_report_without_front_matter_or_verdict_is_not_passed(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-012@2
    root = make_repo(
        built_repo(**change(OPEN_TASKS), **{"speck/changes/2026-12-01-work/review-design.md": "# no front matter\n"})
    )
    repo = load(root)
    chg = repo.items["CHG-WORK-20261201"]
    assert not review_passed(chg, "design", lambda path: (root / path).read_text())
    (root / "speck/changes/2026-12-01-work/review-design.md").write_text("---\nother: 1\n---\n")
    assert not review_passed(chg, "design", lambda path: (root / path).read_text())


def test_speck_next_reads_the_review_gates_from_speck_toml(
    make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]
) -> None:
    # verifies: REQ-LOOP-012.1@2
    files = built_repo(**change(OPEN_TASKS), **{"speck.toml": '[loop]\nreview = ["design"]\n'})
    root = make_repo(files)
    assert run_app(next_command.app, ["--root", str(root)]) == 0
    assert capsys.readouterr().out.strip() == "review CHG-WORK-20261201 gate design"
    assert run_app(next_command.app, ["--root", str(root), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["gate"] == "design"


AGENT_ADR = """
---
id: ADR-0005
status: accepted
decided-by: agent
---
# Cache the parsed spec
"""
USER_ADR = AGENT_ADR.replace("ADR-0005", "ADR-0004").replace("decided-by: agent\n", "")


def change_proposal(change_id: str, status: str) -> str:
    """A minimal proposal.md for ``change_id`` with the given status."""
    return f"---\nid: {change_id}\nstatus: {status}\n---\n# {change_id}\n"


def test_oldest_open_change_comes_first(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-005.1@1
    root = make_repo(
        {
            "speck/changes/2026-12-10-alpha/proposal.md": change_proposal("CHG-ALPHA-20261210", "approved"),
            "speck/changes/2026-12-01-zulu/proposal.md": change_proposal("CHG-ZULU-20261201", "approved"),
        }
    )
    assert [change.id for change in open_changes(load(root))] == ["CHG-ZULU-20261201", "CHG-ALPHA-20261210"]


def test_inbox_lists_agent_decisions_that_block_nothing(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-003.2@3
    root = make_repo(
        built_repo(
            **{
                "speck/decisions/adr-0005-cache.md": AGENT_ADR,
                "speck/decisions/adr-0004-cache.md": USER_ADR,
            }
        )
    )
    found = {entry.item_id: entry for entry in inbox(load(root), lambda path: (root / path).read_text())}
    assert found["ADR-0005"].kind == "agent-decision" and found["ADR-0005"].blocks == ()
    assert "ADR-0004" not in found


def test_inbox_lists_changes_waiting_for_approval(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-003.3@3
    waiting, approved = "CHG-LATE_COMPLETION-20261125", "CHG-TAGS-20261120"
    root = make_repo(
        built_repo(
            **{
                "speck/changes/2026-11-25-late-completion/proposal.md": change_proposal(waiting, "draft"),
                "speck/changes/2026-11-20-tags/proposal.md": change_proposal(approved, "approved"),
            }
        )
    )
    found = {entry.item_id: entry for entry in inbox(load(root), lambda path: (root / path).read_text())}
    assert found[waiting].kind == "change"
    assert found[approved].kind == "open-change"


def test_inbox_lists_open_changes_that_block_nothing(make_repo: MakeRepo) -> None:
    # verifies: REQ-LOOP-003.4@3
    in_flight, finished = "CHG-TAGS-20261120", "CHG-SEARCH-20261110"
    root = make_repo(
        built_repo(
            **{
                "speck/changes/2026-11-20-tags/proposal.md": change_proposal(in_flight, "in-progress"),
                "speck/changes/2026-11-10-search/proposal.md": change_proposal(finished, "done"),
            }
        )
    )
    found = {entry.item_id: entry for entry in inbox(load(root), lambda path: (root / path).read_text())}
    assert found[in_flight].kind == "open-change" and found[in_flight].blocks == ()
    assert "in-progress" in found[in_flight].text
    assert finished not in found


def test_inbox_prints_one_labelled_block_per_entry(make_repo: MakeRepo, capsys: pytest.CaptureFixture[str]) -> None:
    # verifies: REQ-LOOP-003.5@3
    root = make_repo(built_repo(**{"speck/decisions/adr-0002-weekday.md": OPEN_ADR}))
    assert run_app(inbox_command.app, ["--root", str(root)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("-" * 64) and lines[0].endswith("1 of 1")
    assert [line.split()[0] for line in lines[1:]] == ["kind", "id", "source", "text", "blocks"]
    assert lines[2].split() == ["id", "ADR-0002"] and lines[5].split() == ["blocks", "REQ-TASK-007"]

    assert run_app(inbox_command.app, ["--root", str(root), "--json"]) == 0
    json_lines = capsys.readouterr().out.splitlines()
    assert len(json_lines) == 1 and json.loads(json_lines[0])["item_id"] == "ADR-0002"
