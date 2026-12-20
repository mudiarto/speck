"""Scaffolding: plan new items and files from templates, then apply the plan.

Logic layer. Planning is pure and returns PlannedWrite records; only
``apply_writes`` touches the disk, so ``--dry-run`` is the same code path minus
one call (DES-SCAFFOLD, QUAL-003).

implements: REQ-CHANGE-003@1, REQ-CHANGE-004@3, REQ-CHANGE-005@1, REQ-CHANGE-006@1, REQ-CHANGE-007@1, REQ-DERIVED-010@1
implements: REQ-DERIVED-011@2, REQ-DERIVED-012@1, REQ-LOOP-004@2, REQ-LOOP-010@1, REQ-PARSE-008@1
implements: DES-SCAFFOLD, DES-SCAFFOLD-001@1, DES-SCAFFOLD-002@1
implements: QUAL-003@2
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from importlib import resources
from pathlib import Path
from string import Template

from speck.config import Config
from speck.model import DECIDED_BY, DECIDED_BY_USER, NAME_PATTERN, Item, Kind, Repo, is_agent_decision
from speck.progress import STUCK_KEY, Task
from speck.queries import ImpactEntry

CREATE = "create"
APPEND = "append"
SKIP = "skip"
# WHY a separate action: it is the one write that replaces existing text, and
# QUAL-003 allows it only for metadata (a status line or front matter).
UPDATE = "update"

ReadText = Callable[[str], str]

# Where speck-init puts each starter file, relative to the repo root.
# WHY a table: the layout is part of the spec (README of the spec folder), and a
# table keeps it reviewable in one place.
_INIT_FILES: tuple[tuple[str, str], ...] = (
    ("AGENTS.md", "AGENTS.md"),
    # WHY: Claude Code reads CLAUDE.md, not AGENTS.md; the import makes it see the
    # spec-link rule (REQ-CHANGE-005).
    ("CLAUDE.md", "CLAUDE.md"),
    ("speck.toml", "speck.toml"),
    ("{spec}/README.md", "README.md"),
    ("{spec}/product/vision.md", "vision.md"),
    ("{spec}/product/principles.md", "principles.md"),
    ("{spec}/product/glossary.md", "glossary.md"),
    ("{spec}/architecture/overview.md", "overview.md"),
    ("{spec}/architecture/domain-model.md", "domain-model.md"),
    ("{spec}/conventions/coding.md", "coding.md"),
)
# Group 1: "status:" and its spacing; 2: the value; 3: any comment and the line end.
_INIT_DIRS = ("specs", "architecture/components", "decisions", "tests", "changes")


@dataclass(frozen=True)
class PlannedWrite:
    """One file change in a plan, not yet applied.

    Planning returns these so ``--dry-run`` can show them without touching disk.

    Attributes:
        path: Path relative to the repo root.
        action: CREATE, APPEND, UPDATE or SKIP.
        content: The text to write or append.
        item_id: The item the write creates or changes, if any.

    implements: DES-SCAFFOLD, QUAL-003@2
    """

    path: str  # relative to the repo root
    action: str  # CREATE, APPEND or SKIP
    content: str
    item_id: str | None = None


def template(name: str, template_dir: str | None = None) -> Template:
    """Load a template by its path under ``speck/templates``, preferring the user's copy.

    Args:
        name: Template path under the templates folder, such as ``adr.md``.
        template_dir: The user's personal template folder, or None.

    Returns:
        The template, from the personal copy when one exists.

    implements: REQ-CHANGE-006@1
    """
    if template_dir:
        personal = Path(template_dir) / name
        if personal.is_file():
            return Template(personal.read_text(encoding="utf-8"))
    return Template(resources.files("speck").joinpath("templates", name).read_text(encoding="utf-8"))


def slugify(title: str) -> str:
    """Kebab-case slug for file and change names.

    Args:
        title: Free text title.

    Returns:
        Lowercase words joined by single hyphens.

    >>> slugify("Sync strategy: CRDT vs. SQLite!")
    'sync-strategy-crdt-vs-sqlite'
    """
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def name_of(title: str) -> str:
    """The NAME part of an ID: the title's words in upper case, joined by ``_``.

    The same words as ``slugify``, so an ID and its file name always agree.

    Args:
        title: Free text title.

    Returns:
        A NAME such as ``DOMAIN_MODEL``.

    Raises:
        ValueError: If the title does not start with a letter, which a NAME must.

    implements: REQ-CHANGE-004@3

    >>> name_of("Domain model")
    'DOMAIN_MODEL'
    >>> name_of("Sync strategy: CRDT vs. SQLite!")
    'SYNC_STRATEGY_CRDT_VS_SQLITE'
    """
    name = slugify(title).upper().replace("-", "_")
    # WHY refuse: a NAME starting with a digit is not an ID, so the item would be invisible (ADR-0019).
    if not re.fullmatch(NAME_PATTERN, name):
        raise ValueError(f"title must start with a letter: {title!r}")
    return name


def change_folder_name(change_id: str) -> str | None:
    """The folder a change lives in: its date first, then its name in kebab case.

    ``plan_new_change`` writes this folder, and ``speck-done`` looks it up from
    the ID, so both use this one rule.

    Args:
        change_id: A change ID such as ``CHG-LATE_COMPLETION-20261210``.

    Returns:
        The folder name, such as ``2026-12-10-late-completion``, or None when the
        text is not a change ID.

    implements: REQ-CHANGE-004@3, REQ-CHANGE-007@1

    >>> change_folder_name("CHG-LATE_COMPLETION-20261210")
    '2026-12-10-late-completion'
    >>> change_folder_name("CHG-../etc-20261210") is None
    True
    """
    match = re.fullmatch(rf"CHG-(?P<name>{NAME_PATTERN})-(?P<y>\d{{4}})(?P<m>\d{{2}})(?P<d>\d{{2}})", change_id)
    if match is None:
        return None
    slug = match.group("name").lower().replace("_", "-")
    return f"{match.group('y')}-{match.group('m')}-{match.group('d')}-{slug}"


def _highest_number(repo: Repo, pattern: re.Pattern[str]) -> int:
    """Return the highest number captured by ``pattern`` over every defined ID, or 0."""
    numbers = [int(match.group(1)) for item_id in repo.definitions for match in [pattern.fullmatch(item_id)] if match]
    return max(numbers, default=0)


def next_requirement_id(repo: Repo, capability: str) -> str:
    """Next free ``REQ-<CAP>-<NNN>``, never reusing a number.

    WHY ``definitions`` and not only active items: removed requirements keep
    their IDs forever, so their numbers are taken too.

    Args:
        repo: The parsed repository.
        capability: Upper-case capability code, such as ``TASK``.

    Returns:
        The new requirement ID.

    implements: REQ-CHANGE-004@3
    """
    highest = _highest_number(repo, re.compile(rf"REQ-{re.escape(capability)}-(\d+)"))
    return f"REQ-{capability}-{highest + 1:03d}"


def next_numbered_id(repo: Repo, prefix: str, width: int = 4) -> str:
    """Next free ``<prefix>-<NNNN>`` for ADR, TP, QUAL and similar sequences.

    Args:
        repo: The parsed repository.
        prefix: The ID prefix, such as ``ADR``.
        width: Zero-padded digit count.

    Returns:
        The new ID.

    implements: REQ-CHANGE-004@3
    """
    highest = _highest_number(repo, re.compile(rf"{re.escape(prefix)}-(\d+)"))
    return f"{prefix}-{highest + 1:0{width}d}"


def _capability_file(repo: Repo, capability: str) -> str | None:
    """Return the spec file that already holds the capability's requirements, or None."""
    for item in repo.items_of(Kind.REQUIREMENT):
        if item.id.startswith(f"REQ-{capability}-"):
            return item.source.path
    return None


def plan_new_requirement(
    repo: Repo, config: Config, capability: str, title: str, spec_file: str | None
) -> list[PlannedWrite]:
    """Append a requirement block to its capability's spec file, creating the file if needed.

    Args:
        repo: The parsed repository.
        config: Supplies the spec folder and template folder.
        capability: Capability code; upper-cased here.
        title: The requirement title.
        spec_file: Explicit target file, or None to find or create one.

    Returns:
        The planned writes.

    implements: REQ-CHANGE-004@3
    """
    capability = capability.upper()
    item_id = next_requirement_id(repo, capability)
    block = template("requirement.md", config.template_dir).safe_substitute(id=item_id, title=title)
    target_path = spec_file or _capability_file(repo, capability)
    if target_path is None:
        target_path = f"{config.spec_dir}/specs/{capability.lower()}.md"
        header = template("capability.md", config.template_dir).safe_substitute(
            capability=capability, title=capability.title()
        )
        return [PlannedWrite(target_path, CREATE, f"{header}\n{block}", item_id)]
    return [PlannedWrite(target_path, APPEND, f"\n{block}", item_id)]


def plan_new_adr(repo: Repo, config: Config, title: str, today: date) -> list[PlannedWrite]:
    """Plan a new decision file with the next ADR number.

    Args:
        repo: The parsed repository.
        config: Supplies the spec folder and template folder.
        title: The decision title.
        today: The date written in the front matter.

    Returns:
        The planned writes.

    implements: REQ-CHANGE-004@3
    """
    item_id = next_numbered_id(repo, "ADR")
    path = f"{config.spec_dir}/decisions/{item_id.lower()}-{slugify(title)}.md"
    content = template("adr.md", config.template_dir).safe_substitute(id=item_id, title=title, date=today.isoformat())
    return [PlannedWrite(path, CREATE, content, item_id)]


def plan_new_test_plan(repo: Repo, config: Config, title: str) -> list[PlannedWrite]:
    """Plan a new test plan file with the next TP number.

    Args:
        repo: The parsed repository.
        config: Supplies the spec folder and template folder.
        title: The test plan title.

    Returns:
        The planned writes.

    implements: REQ-CHANGE-004@3
    """
    item_id = next_numbered_id(repo, "TP")
    path = f"{config.spec_dir}/tests/{item_id.lower()}-{slugify(title)}.md"
    return [
        PlannedWrite(
            path,
            CREATE,
            template("test-plan.md", config.template_dir).safe_substitute(id=item_id, title=title),
            item_id,
        )
    ]


def plan_new_design(config: Config, title: str) -> list[PlannedWrite]:
    """One file per design; a ``<slug>/`` folder beside it is the author's to add later.

    Args:
        config: Supplies the spec folder and template folder.
        title: The design title.

    Returns:
        The planned writes.

    Raises:
        ValueError: If the title does not start with a letter.

    implements: REQ-CHANGE-004@3, REQ-DERIVED-012@1
    """
    slug = slugify(title)
    item_id = f"DES-{name_of(title)}"
    path = f"{config.spec_dir}/architecture/components/{slug}.md"
    return [
        PlannedWrite(
            path, CREATE, template("design.md", config.template_dir).safe_substitute(id=item_id, title=title), item_id
        )
    ]


def plan_new_derived(repo: Repo, config: Config, design_id: str, title: str) -> tuple[list[PlannedWrite], str | None]:
    """Append the next ``DES-<NAME>-<NNN>`` to its design's own file.

    Numbers are never reused, so a removed rule keeps its number.

    Args:
        repo: The parsed repository, used to find the design and the highest number.
        config: Supplies the template folder.
        design_id: The design that will own the new rule.
        title: The title of the derived requirement.

    Returns:
        (writes, refusal). A refusal means no writes, for example when the design
        does not exist.

    implements: REQ-DERIVED-011@2, DES-SCAFFOLD-001@1
    """
    design = repo.item(design_id)
    if design is None or design.kind is not Kind.DESIGN:
        # WHY refuse: a heading no design owns would be an orphan at once (DES-SCAFFOLD-001).
        return [], f"{design_id}: no such design"
    # WHY definitions across every file: rules in the design's folder and removed
    # ones keep their numbers, so neither may be reused (REQ-DERIVED-011).
    highest = _highest_number(repo, re.compile(rf"{re.escape(design.id)}-(\d+)"))
    item_id = f"{design.id}-{highest + 1:03d}"
    block = template("derived.md", config.template_dir).safe_substitute(id=item_id, title=title)
    return [PlannedWrite(design.source.path, APPEND, f"\n{block}", item_id)], None


def plan_new_change(config: Config, title: str, today: date) -> list[PlannedWrite]:
    """A dated change folder with a proposal and a task list in layer order.

    Args:
        config: Supplies the spec folder and template folder.
        title: The change title.
        today: The date in the folder and ID.

    Returns:
        The planned writes for proposal.md and tasks.md.

    Raises:
        ValueError: If the title does not start with a letter.

    implements: REQ-CHANGE-004@3
    """
    item_id = f"CHG-{name_of(title)}-{today:%Y%m%d}"
    folder = f"{config.spec_dir}/changes/{change_folder_name(item_id)}"
    return [
        PlannedWrite(
            f"{folder}/proposal.md",
            CREATE,
            template("change-proposal.md", config.template_dir).safe_substitute(id=item_id, title=title),
            item_id,
        ),
        PlannedWrite(
            f"{folder}/tasks.md",
            CREATE,
            template("change-tasks.md", config.template_dir).safe_substitute(title=title),
            item_id,
        ),
    ]


def plan_new_goal(repo: Repo, config: Config, title: str) -> list[PlannedWrite]:
    """Append the next ``GOAL-NNN`` to the vision, where goals live.

    Args:
        repo: The parsed repository.
        config: Supplies the spec folder and template folder.
        title: The goal title.

    Returns:
        The planned writes.

    implements: REQ-CHANGE-004@3, REQ-PARSE-008@1
    """
    item_id = next_numbered_id(repo, "GOAL", width=3)
    block = template("goal.md", config.template_dir).safe_substitute(id=item_id, title=title)
    return [PlannedWrite(f"{config.spec_dir}/product/vision.md", APPEND, f"\n{block}", item_id)]


def plan_new_convention(repo: Repo, config: Config, area: str, title: str) -> list[PlannedWrite]:
    """Plan a new convention appended to its area's conventions file.

    Args:
        repo: The parsed repository.
        config: Supplies the spec folder and template folder.
        area: Area code; upper-cased here.
        title: The convention title.

    Returns:
        The planned writes.

    implements: REQ-CHANGE-004@3
    """
    area = area.upper()
    highest = _highest_number(repo, re.compile(rf"CONV-{re.escape(area)}-(\d+)"))
    item_id = f"CONV-{area}-{highest + 1:03d}"
    block = template("convention.md", config.template_dir).safe_substitute(id=item_id, title=title)
    # WHY the existing file first: an area's file need not be named after it,
    # as CODE rules live in coding.md (REQ-CHANGE-004.6).
    existing = next(
        (item.source.path for item in repo.items_of(Kind.CONVENTION) if item.id.startswith(f"CONV-{area}-")), None
    )
    path = existing or f"{config.spec_dir}/conventions/{area.lower()}.md"
    return [PlannedWrite(path, APPEND, f"\n{block}", item_id)]


def plan_init(root: Path, config: Config) -> list[PlannedWrite]:
    """Starter files for a new repo; existing files are planned as SKIP.

    Args:
        root: The repository root.
        config: Supplies the spec folder and template folder.

    Returns:
        The planned writes; nothing existing is overwritten.

    implements: REQ-CHANGE-005@1, REQ-CHANGE-006@1
    """
    writes: list[PlannedWrite] = []
    for target_pattern, template_name in _INIT_FILES:
        target_path = target_pattern.format(spec=config.spec_dir)
        action = SKIP if (root / target_path).exists() else CREATE
        content = template(f"init/{template_name}", config.template_dir).safe_substitute() if action == CREATE else ""
        writes.append(PlannedWrite(target_path, action, content))
    for directory in _INIT_DIRS:
        keep_path = f"{config.spec_dir}/{directory}/.gitkeep"
        # WHY .gitkeep: git does not track empty folders, and the layout should
        # be visible in a fresh repo.
        has_files = (root / config.spec_dir / directory).is_dir() and any(
            (root / config.spec_dir / directory).iterdir()
        )
        writes.append(PlannedWrite(keep_path, SKIP if has_files else CREATE, ""))
    return writes


def plan_impact_tasks(tasks_path: str, entries: list[ImpactEntry], today: date) -> list[PlannedWrite]:
    """Append the impact list to a change's tasks.md as unchecked tasks.

    Args:
        tasks_path: Repo-relative path of the tasks file.
        entries: Impact entries, already in layer order.
        today: The date in the section heading.

    Returns:
        One APPEND write.

    implements: REQ-CHANGE-003@1
    """
    lines = [
        f"\n## Impact ({today.isoformat()})\n",
        "Re-check each file, update it, then move its pin to the current revision.\n",
    ]
    for entry in entries:
        pin = f"@{entry.pinned_rev}" if entry.pinned_rev is not None else ""
        current = f" -> @{entry.current_rev}" if entry.current_rev is not None and entry.reason != "removed" else ""
        lines.append(
            f"- [ ] [{entry.layer}] `{entry.path}:{entry.line}` {entry.relation} {entry.target_id}{pin}{current} ({entry.reason})"
        )
    return [PlannedWrite(tasks_path, APPEND, "\n".join(lines) + "\n")]


# =============================================================================
# One-line edits: accepting drafts, marking stuck tasks
# =============================================================================

_DRAFT_STATUS = "`status: draft`"
_ACTIVE_STATUS = "`status: active`"
_ACCEPTABLE_KINDS = (Kind.REQUIREMENT, Kind.SCENARIO, Kind.QUALITY, Kind.GOAL, Kind.CONVENTION, Kind.DERIVED)
_REV_PAIR = re.compile(r"`rev:\s*(\d+)`")


def _status_line_index(lines: list[str], heading_line: int) -> int | None:
    """0-based index of the status line right below a defining heading, if it holds a draft status.

    Args:
        lines: The file's lines.
        heading_line: 1-based line of the heading, which is also the 0-based index below it.

    Returns:
        The index, or None when the first non-empty line is not a draft status.
    """
    for index in range(heading_line, len(lines)):
        if not lines[index].strip():
            continue
        return index if _DRAFT_STATUS in lines[index] else None
    return None


def _first_line_index(lines: list[str], heading_line: int) -> int | None:
    """0-based index of the first non-empty line after a heading, if it is a status line.

    Args:
        lines: The file's lines.
        heading_line: 1-based line of the heading, which is also the 0-based index below it.

    Returns:
        The index, or None when that line does not start with a backtick.
    """
    for index in range(heading_line, len(lines)):
        if lines[index].strip():
            return index if lines[index].lstrip().startswith("`") else None
    return None


def _raise_rev(lines: list[str], heading_line: int) -> bool:
    """Add one to the ``rev`` in the status line under a heading.

    Edits ``lines`` in place.

    Args:
        lines: The file's lines.
        heading_line: 1-based line of the heading.

    Returns:
        False when there is no status line, else True.
    """
    index = _first_line_index(lines, heading_line)
    if index is None:
        return False
    line = lines[index]
    match = _REV_PAIR.search(line)
    if match:
        lines[index] = f"{line[: match.start()]}`rev: {int(match.group(1)) + 1}`{line[match.end() :]}"
    else:
        # WHY 2: a status line without rev means rev 1 (REQ-PARSE-002.2).
        ending = "\n" if line.endswith("\n") else ""
        # WHY " | ": easy to type, and the separator speck writes (ADR-0009).
        # implements: DES-SCAFFOLD-002@1
        lines[index] = f"{line.rstrip()} | `rev: 2`{ending}"
    return True


def _accept_one(item: Item, lines: list[str]) -> str | None:
    """Apply the accept edit that fits this kind of item to its file's lines.

    Edits ``lines`` in place.

    Args:
        item: The item to accept.
        lines: The lines of the file that defines it.

    Returns:
        None when accepted, else why it cannot be.
    """
    if item.kind is Kind.CHANGE:
        return _approve_change(item, lines)
    if item.kind is Kind.DECISION:
        return _confirm_agent_decision(item, lines)
    if item.kind in _ACCEPTABLE_KINDS:
        return _activate_draft(item, lines)
    return "only drafts, draft changes and decisions an agent made can be accepted"


def _activate_draft(item: Item, lines: list[str]) -> str | None:
    """Turn the ``status: draft`` line under the item's heading into ``status: active``.

    Args:
        item: A requirement, scenario, quality, goal, convention or derived requirement.
        lines: The lines of the file that defines it; edited in place.

    Returns:
        None when accepted, else why it cannot be.
    """
    if item.status != "draft":
        return f"status is {item.status}, not draft"
    index = _status_line_index(lines, item.source.line)
    if index is None:
        return "no `status: draft` line under its heading"
    lines[index] = lines[index].replace(_DRAFT_STATUS, _ACTIVE_STATUS, 1)
    return None


def _approve_change(item: Item, lines: list[str]) -> str | None:
    """Set ``status: approved`` in a draft change's front matter (REQ-LOOP-004.5).

    Args:
        item: A change.
        lines: The lines of its ``proposal.md``; edited in place.

    Returns:
        None when approved, else why it cannot be.
    """
    if item.status != "draft":
        return f"status is {item.status}, not draft"
    if not _set_front_matter_value(lines, "status", "approved"):
        return "no status line in its front matter"
    return None


def _confirm_agent_decision(item: Item, lines: list[str]) -> str | None:
    """Record that the user confirmed a decision an agent made (REQ-LOOP-004.4, ADR-0018).

    Args:
        item: A decision.
        lines: The lines of its ADR file; edited in place.

    Returns:
        None when confirmed, else why it cannot be.
    """
    if item.status in ("open", "proposed"):
        # WHY this hint: an open ADR is answered by writing its Decision, not by accepting it (ADR-0004).
        return f"status is {item.status}; answer it by writing its Decision"
    if not is_agent_decision(item):
        return f"status is {item.status} and no agent decided it, so there is nothing to confirm"
    if not _set_front_matter_value(lines, DECIDED_BY, DECIDED_BY_USER):
        return f"no `{DECIDED_BY}:` line in its front matter"
    return None


def plan_accept(repo: Repo, read_text: ReadText, item_ids: list[str]) -> tuple[list[PlannedWrite], list[str]]:
    """Accept what waits on the user, by rewriting one line per named ID.

    Three things can be accepted, each with its own edit:

    - a draft item (requirement, scenario, quality, goal, convention, derived
      requirement): its status line becomes ``status: active``. An accepted
      scenario of an active requirement refines that promise, so the
      requirement's ``rev`` goes up by one and older pins become stale (ADR-0003);
    - a draft change: its front matter becomes ``status: approved``;
    - a decision an agent made: its front matter becomes ``decided-by: user``
      (ADR-0018).

    Args:
        repo: The parsed repository.
        read_text: Reads a repo-relative file.
        item_ids: IDs of the items to accept.

    Returns:
        (writes, refusals). Any refusal means no writes at all, so a typo in one
        ID never leaves the spec half accepted.

    implements: REQ-DERIVED-010@1, REQ-LOOP-004@2, QUAL-003@2
    """
    refusals: list[str] = []
    edited: dict[str, list[str]] = {}
    accepted_in: dict[str, list[str]] = {}
    for item_id in item_ids:
        item = repo.item(item_id)
        if item is None:
            refusals.append(f"{item_id}: no such item")
            continue
        path = item.source.path
        lines = edited.setdefault(path, read_text(path).splitlines(keepends=True))
        refusal = _accept_one(item, lines)
        if refusal:
            refusals.append(f"{item_id}: {refusal}")
            continue
        accepted_in.setdefault(path, []).append(item_id)
    refined_ids = sorted(
        {
            item.parent_id
            for item_id in item_ids
            if (item := repo.item(item_id)) is not None and item.kind is Kind.SCENARIO and item.parent_id
        }
    )
    for requirement_id in refined_ids:
        requirement = repo.item(requirement_id)
        if requirement is None or requirement.status != "active":
            continue  # WHY: a draft requirement has made no promise yet, so there is nothing to revise
        path = requirement.source.path
        lines = edited.setdefault(path, read_text(path).splitlines(keepends=True))
        if not _raise_rev(lines, requirement.source.line):
            refusals.append(f"{requirement_id}: no status line to raise its rev")
            continue
        accepted_in.setdefault(path, [])
    if refusals:
        return [], refusals
    writes = [
        PlannedWrite(path, UPDATE, "".join(edited[path]), ", ".join(item_ids_in_file) or None)
        for path, item_ids_in_file in accepted_in.items()
    ]
    return writes, []


def plan_mark_stuck(read_text: ReadText, change: Item, task: Task) -> list[PlannedWrite]:
    """List a task under ``stuck:`` in its change's front matter, so it waits for the user.

    WHY the front matter and not the task line: speck may change metadata but
    never the text people and agents wrote (QUAL-003).

    Args:
        read_text: Reads a repo-relative file.
        change: The change that owns the task.
        task: The stuck task.

    Returns:
        One UPDATE write, or nothing when the change has no front matter.

    implements: REQ-LOOP-010@1, QUAL-003@2
    """
    lines = read_text(change.source.path).splitlines(keepends=True)
    closing = _front_matter_end(lines)
    if closing is None:
        return []
    entry = f'  - "{task.text}"\n'
    key_index = next((index for index in range(1, closing) if lines[index].startswith(f"{STUCK_KEY}:")), None)
    if key_index is None:
        lines.insert(closing, f"{STUCK_KEY}:\n{entry}")
    else:
        insert_at = key_index + 1
        while insert_at < closing and lines[insert_at].lstrip().startswith("- "):
            insert_at += 1
        lines.insert(insert_at, entry)
    return [PlannedWrite(change.source.path, UPDATE, "".join(lines), change.id)]


def plan_close_change(read_text: ReadText, change: Item) -> tuple[list[PlannedWrite], str | None]:
    """Set ``status: done`` in a change's front matter and touch no other character.

    WHY only the value: speck may change metadata but never the text people and
    agents wrote, so the trailing comment on the status line stays (QUAL-003).

    Args:
        read_text: Reads a repo-relative file.
        change: The change to close.

    Returns:
        ``(writes, None)`` with one UPDATE, or ``([], refusal)`` when the change is
        already done or its front matter has no ``status:`` line.

    implements: REQ-CHANGE-007@1, QUAL-003@2
    """
    if change.status == "done":
        return [], f"{change.id} is already done"
    lines = read_text(change.source.path).splitlines(keepends=True)
    if _front_matter_end(lines) is None:
        return [], f"{change.source.path} has no front matter"
    if not _set_front_matter_value(lines, "status", "done"):
        return [], f"{change.source.path} has no status line in its front matter"
    return [PlannedWrite(change.source.path, UPDATE, "".join(lines), change.id)], None


def _front_matter_end(lines: list[str]) -> int | None:
    """Find the closing ``---`` of a file's YAML front matter.

    Args:
        lines: The file's lines.

    Returns:
        The 0-based index of the closing line, or None when the file does not
        start with front matter.
    """
    if not lines or lines[0].strip() != "---":
        return None
    return next((index for index in range(1, len(lines)) if lines[index].strip() == "---"), None)


def _set_front_matter_value(lines: list[str], key: str, value: str) -> bool:
    """Replace the value of one front-matter key, keeping everything else byte for byte.

    WHY only the value: speck may change metadata but never the text people and
    agents wrote, so a trailing comment on the line stays (QUAL-003).

    Edits ``lines`` in place.

    Args:
        lines: The file's lines.
        key: The front-matter key, such as ``status``.
        value: The new value.

    Returns:
        False when there is no front matter or the key is not in it, else True.
    """
    end = _front_matter_end(lines)
    if end is None:
        return False
    # Groups: the key and the spaces after it, the old value, then the rest
    # of the line (a comment and the line ending).
    key_line = re.compile(rf"^({re.escape(key)}:[ \t]*)([^\s#]*)(.*)$", re.DOTALL)
    for index in range(1, end):
        match = key_line.match(lines[index])
        if match:
            lines[index] = f"{match.group(1)}{value}{match.group(3)}"
            return True
    return False


def apply_writes(root: Path, writes: list[PlannedWrite]) -> list[PlannedWrite]:
    """Carry out a plan. Never overwrites: a CREATE whose file now exists becomes SKIP.

    An UPDATE replaces a file whose plan changed only metadata: a status line
    or front matter (``plan_accept``, ``plan_mark_stuck``, ``plan_close_change``),
    or only the order of IDs (``fmt.plan_format``).

    Args:
        root: The repository root.
        writes: The plan to carry out.

    Returns:
        What actually happened, in plan order.

    Raises:
        OSError: If a file cannot be written.

    implements: REQ-CHANGE-004@3, REQ-CHANGE-005@1, REQ-CHANGE-007@1, QUAL-003@2
    """
    done: list[PlannedWrite] = []
    for write in writes:
        target = root / write.path
        if write.action == CREATE:
            if target.exists():
                done.append(PlannedWrite(write.path, SKIP, "", write.item_id))
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(write.content, encoding="utf-8")
        elif write.action == APPEND:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a", encoding="utf-8") as handle:
                handle.write(write.content)
        elif write.action == UPDATE:
            target.write_text(write.content, encoding="utf-8")
        done.append(write)
    return done
