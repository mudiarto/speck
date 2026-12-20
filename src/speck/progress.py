"""Progress of a spec: requirement states, the user's inbox, tasks and the next work item.

Logic layer. Pure functions over a Repo and the text of tasks.md files; the
commands print the results and the build loop acts on them (DES-PROGRESS).

implements: REQ-DERIVED-010@1, REQ-GRAPH-005@1, REQ-LOOP-001@1, REQ-LOOP-002@1, REQ-LOOP-003@3, REQ-LOOP-005@1
implements: REQ-LOOP-006@1, REQ-LOOP-012@2
implements: DES-PROGRESS
"""

from __future__ import annotations

import posixpath
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

from speck.model import IMPLEMENTS, Item, Kind, Repo, Source, find_ids, is_agent_decision, owner_id_of
from speck.parse import parse_front_matter
from speck.rules import check

ReadText = Callable[[str], str]

# Requirement states, in the order they are tested (REQ-LOOP-001).
BLOCKED = "blocked"
STALE = "stale"
NOT_DESIGNED = "not-designed"
NOT_BUILT = "not-built"
NOT_VERIFIED = "not-verified"
VERIFIED = "verified"
STATES = (BLOCKED, STALE, NOT_DESIGNED, NOT_BUILT, NOT_VERIFIED, VERIFIED)

# Work item kinds (REQ-LOOP-005).
TASK = "task"
CLOSE_CHANGE = "close-change"
START_CHANGE = "start-change"
REVIEW = "review"
WAITING = "blocked"
DONE = "done"

_OPEN_DECISION_STATUSES = frozenset({"open", "proposed"})
_CLOSED_CHANGE_STATUSES = frozenset({"done", "dropped"})
# WHY scenarios too: an agent proposes a missing case for an active requirement
# as a draft scenario (ADR-0007).
_DRAFTABLE_KINDS = (Kind.REQUIREMENT, Kind.SCENARIO, Kind.QUALITY, Kind.GOAL, Kind.CONVENTION, Kind.DERIVED)
_MARKER_TEXT = "[NEEDS CLARIFICATION"
# WHY front matter: speck may change metadata but never the body text the user
# and agents wrote (QUAL-003), so a stuck task is listed in its change's header.
STUCK_KEY = "stuck"
_TASK_LINE = re.compile(r"^\s*[-*] \[(?P<mark>[ xX])\] (?P<text>.*)$")
_FENCE = re.compile(r"^\s*(```|~~~)")


def _owner_id(item_id: str) -> str:
    """The ID a block applies to: a scenario's block is its requirement's.

    Args:
        item_id: Any item ID.

    Returns:
        The parent ID for a scenario or test case, else the ID itself.

    >>> _owner_id("REQ-A-001.2"), _owner_id("ADR-0001")
    ('REQ-A-001', 'ADR-0001')
    """
    return owner_id_of(item_id)


# =============================================================================
# Questions and what they block
# =============================================================================


@dataclass(frozen=True)
class InboxItem:
    """Something waiting on the user: a decision, an answer or an acceptance (REQ-LOOP-003).

    Attributes:
        kind: draft, decision, clarification, stuck or spec-gap.
        text: What the user is asked.
        source: Where it is written.
        item_id: The item it concerns, if any.
        blocks: IDs that this question holds up.

    implements: REQ-LOOP-003@3
    """

    kind: str  # "draft", "decision", "clarification" or "spec-gap"
    text: str
    source: Source
    item_id: str | None = None
    blocks: tuple[str, ...] = ()


def _open_decisions(repo: Repo) -> list[Item]:
    """Return decisions that are still open or only proposed."""
    return [item for item in repo.items_of(Kind.DECISION) if item.status in _OPEN_DECISION_STATUSES]


def _affected_ids(repo: Repo, decision: Item) -> tuple[str, ...]:
    """Return the sorted requirement IDs a decision says it affects."""
    return tuple(
        sorted({_owner_id(link.target_id) for link in repo.links_from(decision.id) if link.relation == "affects"})
    )


def draft_ids(repo: Repo) -> set[str]:
    """Items written by an agent or the user that the user has not accepted yet.

    Args:
        repo: The parsed repository.

    Returns:
        The IDs whose status is ``draft``.

    implements: REQ-LOOP-002@1
    """
    return {item.id for item in repo.items_of(*_DRAFTABLE_KINDS) if item.status == "draft"}


def blocked_ids(repo: Repo) -> set[str]:
    """IDs that an open question holds up.

    WHY per item and not global: the user wants the loop to keep building
    everything a question does not touch (ADR-0007).

    Args:
        repo: The parsed repository.

    Returns:
        IDs affected by an open decision or holding a clarification marker.

    implements: REQ-LOOP-002@1
    """
    blocked: set[str] = set()
    for decision in _open_decisions(repo):
        blocked.update(_affected_ids(repo, decision))
    for marker in repo.markers:
        if marker.item_id:
            blocked.add(_owner_id(marker.item_id))
    return blocked


def inbox(repo: Repo, read_text: ReadText) -> list[InboxItem]:
    """The user's inbox: drafts, open changes, decisions, markers, stuck tasks and spec gaps.

    Args:
        repo: The parsed repository.
        read_text: Reads a repo-relative file, for stuck tasks.

    Returns:
        The entries, sorted by where they are written.

    implements: REQ-DERIVED-010@1, REQ-LOOP-003@3
    """
    found: list[InboxItem] = []
    for item in repo.items_of(*_DRAFTABLE_KINDS):
        if item.status == "draft":
            found.append(InboxItem("draft", f"{item.id} is a draft: {item.title}", item.source, item.id, (item.id,)))
    for change in open_changes(repo):
        if change.status == "draft":
            found.append(
                InboxItem("change", f"{change.id} waits for approval: {change.title}", change.source, change.id)
            )
        else:
            # WHY listed although it blocks nothing: the user should see which changes
            # are in flight or were never closed, not only how many (REQ-LOOP-003.4).
            found.append(
                InboxItem("open-change", f"{change.id} is {change.status}: {change.title}", change.source, change.id)
            )
    for decision in repo.items_of(Kind.DECISION):
        # WHY no blocks: an agent's decision is already in force; the entry only
        # asks the user to confirm or overturn it (ADR-0018).
        if is_agent_decision(decision):
            found.append(
                InboxItem(
                    "agent-decision",
                    f"{decision.id} was decided by an agent: {decision.title}",
                    decision.source,
                    decision.id,
                )
            )
    for decision in _open_decisions(repo):
        found.append(
            InboxItem(
                "decision",
                f"{decision.id} is {decision.status}: {decision.title}",
                decision.source,
                decision.id,
                _affected_ids(repo, decision),
            )
        )
    for marker in repo.markers:
        blocks = (_owner_id(marker.item_id),) if marker.item_id else ()
        found.append(InboxItem("clarification", marker.text, marker.source, marker.item_id, blocks))
    for change in open_changes(repo):
        for task_text in stuck_tasks(change, read_text):
            found.append(InboxItem("stuck", f"{change.id} task is stuck: {task_text}", change.source, change.id))
    for test_case in repo.items_of(Kind.TEST_CASE):
        if test_case.fields.get("covers", "").lower() == "none":
            found.append(
                InboxItem("spec-gap", f"{test_case.id} covers no requirement: {test_case.title}", test_case.source)
            )
    return sorted(found, key=lambda entry: entry.source)


# =============================================================================
# Requirement states
# =============================================================================


def requirement_flags(repo: Repo) -> dict[str, tuple[str, ...]]:
    """Every condition that holds for each active requirement (REQ-GRAPH-005).

    WHY built from ``speck check`` findings: "stale", "not designed" and "not
    verified" then mean exactly what the checker reports, so the loop, the gate
    and the viewers can never disagree.

    Args:
        repo: The parsed repository.

    Returns:
        Requirement ID to its flags, in the order blocked, stale, not-designed,
        not-built, not-verified. A verified requirement has none.

    implements: REQ-GRAPH-005@1, REQ-LOOP-001@1
    """
    findings_by_rule: dict[str, set[str]] = {}
    for finding in check(repo):
        if finding.item_id:
            findings_by_rule.setdefault(finding.rule, set()).add(_owner_id(finding.item_id))
    implemented = {_owner_id(link.target_id) for link in repo.links if link.relation == IMPLEMENTS}
    blocked = blocked_ids(repo)
    flags: dict[str, tuple[str, ...]] = {}
    for requirement in repo.items_of(Kind.REQUIREMENT):
        if requirement.status != "active":
            continue
        rid = requirement.id
        held = (
            (BLOCKED, rid in blocked),
            (STALE, rid in findings_by_rule.get("stale-pin", set())),
            (NOT_DESIGNED, rid in findings_by_rule.get("not-designed", set())),
            (NOT_BUILT, rid not in implemented),
            (NOT_VERIFIED, rid in findings_by_rule.get("not-verified", set())),
        )
        flags[rid] = tuple(name for name, applies in held if applies)
    return flags


def requirement_states(repo: Repo) -> dict[str, str]:
    """The state of each active requirement (REQ-LOOP-001).

    WHY the first flag: one source of truth, so a state can never disagree with
    the flags a viewer shows (REQ-GRAPH-005).

    Args:
        repo: The parsed repository.

    Returns:
        Requirement ID to one of the STATES values.

    implements: REQ-GRAPH-005@1, REQ-LOOP-001@1
    """
    return {rid: (held[0] if held else VERIFIED) for rid, held in requirement_flags(repo).items()}


# =============================================================================
# Changes and their tasks
# =============================================================================


@dataclass(frozen=True)
class Task:
    """One checklist line of a change's tasks.md.

    Attributes:
        change_id: The change that owns the file.
        source: Where the line is.
        text: The task text.
        done: True when the box is ticked.
        item_ids: IDs named in the text.

    implements: REQ-LOOP-005@1
    """

    change_id: str
    source: Source
    text: str
    done: bool
    item_ids: tuple[str, ...] = ()

    @property
    def has_marker(self) -> bool:
        """True when the task text holds an open clarification marker."""
        return _MARKER_TEXT in self.text


def tasks_path(change: Item) -> str:
    """Return the path of tasks.md, which sits next to the change's proposal.md.

    Args:
        change: A change item.

    Returns:
        The repo-relative path of its tasks file.
    """
    return posixpath.join(posixpath.dirname(change.source.path), "tasks.md")


def read_tasks(change_id: str, path: str, text: str) -> list[Task]:
    """Checklist lines outside code fences, in file order.

    Args:
        change_id: The change that owns the file.
        path: Repo-relative path of the tasks file.
        text: The file contents.

    Returns:
        One Task per checklist line.

    implements: REQ-LOOP-005@1

    >>> [t.item_ids for t in read_tasks("CHG-x", "t.md", "- [ ] build REQ-A-001.2\\n```\\n- [ ] no\\n```\\n- [x] d")]
    [('REQ-A-001.2',), ()]
    """
    found: list[Task] = []
    in_fence = False
    for line_number, line in enumerate(text.splitlines(), start=1):
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        match = _TASK_LINE.match(line) if not in_fence else None
        if match:
            item_ids = tuple(dict.fromkeys(item_id for item_id, _rev in find_ids(match.group("text"))))
            found.append(
                Task(
                    change_id,
                    Source(path, line_number),
                    match.group("text").strip(),
                    match.group("mark") != " ",
                    item_ids,
                )
            )
    return found


def open_changes(repo: Repo) -> list[Item]:
    """Changes not yet done or dropped, oldest first.

    Args:
        repo: The parsed repository.

    Returns:
        The open change items, by the date that ends their ID, then by ID.

    implements: REQ-LOOP-005@1
    """
    open_items = [change for change in repo.items_of(Kind.CHANGE) if change.status not in _CLOSED_CHANGE_STATUSES]
    # WHY sort by the date part: the date ends a change ID, so sorting by ID would
    # order changes by name, not age (ADR-0019).
    return sorted(open_items, key=lambda change: (change.id.rsplit("-", 1)[-1], change.id))


def stuck_tasks(change: Item, read_text: ReadText) -> list[str]:
    """Task texts the build loop gave up on, from the change's ``stuck:`` front matter.

    Args:
        change: A change item.
        read_text: Reads a repo-relative file.

    Returns:
        The stuck task texts; empty when the file cannot be read.

    implements: REQ-LOOP-010@1
    """
    try:
        value = parse_front_matter(read_text(change.source.path)).fields.get(STUCK_KEY)
    except OSError:
        return []
    if isinstance(value, list):
        return value
    return [value] if value else []


def review_passed(change: Item, gate: str, read_text: ReadText) -> bool:
    """True when the change's ``review-<gate>.md`` says ``verdict: passed``.

    WHY anything else is False: a missing, unreadable or malformed report must
    never open a gate by accident (REQ-LOOP-012).

    Args:
        change: A change item.
        gate: The review gate, design or code.
        read_text: Reads a repo-relative file.

    Returns:
        True only for a readable report whose front matter has ``verdict: passed``.

    implements: REQ-LOOP-012@2
    """
    path = posixpath.join(posixpath.dirname(change.source.path), f"review-{gate}.md")
    try:
        return parse_front_matter(read_text(path)).fields.get("verdict") == "passed"
    except OSError:
        return False


def _gate_pending(change: Item, gate: str, review_gates: tuple[str, ...], read_text: ReadText) -> bool:
    """True when ``gate`` is switched on and the change has not passed it."""
    return gate in review_gates and not review_passed(change, gate, read_text)


def _change_tasks(change: Item, read_text: ReadText) -> list[Task]:
    """Return the tasks of a change, or none when it has no tasks.md."""
    path = tasks_path(change)
    try:
        text = read_text(path)
    except OSError:
        return []  # WHY: a change without tasks.md has nothing left to do but close
    return read_tasks(change.id, path, text)


def task_is_blocked(task: Task, held_ids: set[str], stuck: list[str]) -> bool:
    """A task waits when it is stuck, holds a marker, or names an item held by a question.

    Args:
        task: The task to judge.
        held_ids: IDs held by questions or drafts.
        stuck: Task texts the loop gave up on.

    Returns:
        True when the task must not be started.

    implements: REQ-LOOP-005@1
    """
    if task.has_marker or task.text in stuck:
        return True
    # WHY both: a draft scenario holds only tasks that name it, while a blocked
    # requirement holds tasks that name any of its scenarios.
    return any(item_id in held_ids or _owner_id(item_id) in held_ids for item_id in task.item_ids)


# =============================================================================
# Next work item
# =============================================================================


@dataclass(frozen=True)
class WorkItem:
    """What the loop should do next (REQ-LOOP-005).

    Attributes:
        kind: task, review, close-change, start-change, blocked or done.
        change_id: The change involved, if any.
        task: The task to do, for the task kind.
        item_ids: IDs the work concerns.
        question_count: How many questions wait, for the blocked kind.
        gate: The review gate (design or code), for the review kind.

    implements: REQ-LOOP-005@1, REQ-LOOP-012@2
    """

    kind: str
    change_id: str | None = None
    task: Task | None = None
    item_ids: tuple[str, ...] = ()
    question_count: int = 0
    gate: str | None = None

    @property
    def key(self) -> tuple[str, ...]:
        """Identity used to count attempts at the same work, so the loop can tell it is stuck.

        implements: REQ-LOOP-010@1
        """
        task_text = self.task.text if self.task else ""
        return (self.kind, self.change_id or "", task_text, self.gate or "", *self.item_ids)

    def describe(self) -> str:
        """One line whose first word is the kind, so a shell can read it."""
        if self.kind == TASK and self.task:
            return f"task {self.change_id} {self.task.source}: {self.task.text}"
        if self.kind == REVIEW:
            return f"review {self.change_id} gate {self.gate}"
        if self.kind == CLOSE_CHANGE:
            return f"close-change {self.change_id}"
        if self.kind == START_CHANGE:
            return f"start-change {', '.join(self.item_ids)}"
        if self.kind == WAITING:
            return f"blocked {self.question_count} question(s) wait for the user: run speck inbox"
        return "done"


def next_work(repo: Repo, read_text: ReadText, review_gates: tuple[str, ...] = ()) -> WorkItem:
    """The single next thing to do, in the order REQ-LOOP-005 gives.

    Args:
        repo: The parsed repository.
        read_text: Reads a repo-relative file.
        review_gates: Gates that need a passed review report (``[loop] review``).

    Returns:
        The next WorkItem; kind ``done`` when nothing is left.

    implements: REQ-LOOP-005@1, REQ-LOOP-012@2
    """
    held_ids = blocked_ids(repo) | draft_ids(repo)
    changes = open_changes(repo)
    tasks_by_change = {change.id: _change_tasks(change, read_text) for change in changes}
    for change in changes:
        stuck = stuck_tasks(change, read_text)
        for task in tasks_by_change[change.id]:
            if not task.done and not task_is_blocked(task, held_ids, stuck):
                # WHY: an unreviewed design must be reviewed before any task is built (REQ-LOOP-012)
                if _gate_pending(change, "design", review_gates, read_text):
                    return WorkItem(REVIEW, change.id, gate="design")
                return WorkItem(TASK, change.id, task, task.item_ids)
    for change in changes:
        if all(task.done for task in tasks_by_change[change.id]):
            # WHY: an unreviewed code change must be reviewed before it closes (REQ-LOOP-012)
            if _gate_pending(change, "code", review_gates, read_text):
                return WorkItem(REVIEW, change.id, gate="code")
            return WorkItem(CLOSE_CHANGE, change.id)
    # WHY skip IDs an open change already names: their work is that change's
    # tasks, even while those wait for an answer; a second change would duplicate it.
    in_open_change = {
        _owner_id(link.target_id)
        for change in changes
        for link in repo.links_from(change.id)
        if link.relation in ("adds", "modifies")
    }
    states = requirement_states(repo)
    workable = [
        repo.items[requirement_id]
        for requirement_id, state in states.items()
        if state not in (BLOCKED, VERIFIED) and requirement_id not in in_open_change
    ]
    if workable:
        first_file = min(item.source for item in workable).path
        in_file = sorted((item for item in workable if item.source.path == first_file), key=lambda item: item.source)
        return WorkItem(START_CHANGE, item_ids=tuple(item.id for item in in_file))
    waiting = inbox(repo, read_text)
    if waiting or changes:
        return WorkItem(WAITING, question_count=len(waiting))
    return WorkItem(DONE)


# =============================================================================
# Summary
# =============================================================================


@dataclass(frozen=True)
class Summary:
    """How far along the spec is (REQ-LOOP-006).

    Attributes:
        states: Requirement state to count.
        question_count: Entries in the inbox.
        open_change_count: Changes not yet done or dropped.

    implements: REQ-LOOP-006@1
    """

    states: dict[str, int] = field(default_factory=dict)
    question_count: int = 0
    open_change_count: int = 0

    @property
    def complete(self) -> bool:
        """True when everything is verified and no question or change is open."""
        built = all(count == 0 for state, count in self.states.items() if state != VERIFIED)
        return built and self.question_count == 0 and self.open_change_count == 0


def summary(repo: Repo, read_text: ReadText) -> Summary:
    """Count requirements by state and add the open questions and changes.

    Args:
        repo: The parsed repository.
        read_text: Reads a repo-relative file.

    Returns:
        The Summary.

    implements: REQ-LOOP-006@1
    """
    counts = Counter(requirement_states(repo).values())
    return Summary(
        {state: counts.get(state, 0) for state in STATES}, len(inbox(repo, read_text)), len(open_changes(repo))
    )
