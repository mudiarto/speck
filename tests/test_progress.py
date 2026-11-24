"""Tests for requirement states, the inbox, tasks and the next work item.

implements: DES-progress
"""

from __future__ import annotations

from pathlib import Path

from conftest import IMPLEMENTS, STORE_DESIGN, TASK_SPEC, VERIFIES, MakeRepo, load
from speck.progress import (
    BLOCKED,
    CLOSE_CHANGE,
    DONE,
    NOT_BUILT,
    STALE,
    START_CHANGE,
    TASK,
    VERIFIED,
    WAITING,
    WorkItem,
    inbox,
    next_work,
    requirement_states,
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
        "speck/changes/2026-12-01-work/proposal.md": f"---\nid: CHG-2026-12-01-work\nstatus: {status}\n---\n# Work\n",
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
    # verifies: REQ-LOOP-003.1@1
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
    assert (work.kind, work.change_id) == (CLOSE_CHANGE, "CHG-2026-12-01-work")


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
