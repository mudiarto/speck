"""Domain model: items, links, findings and the ID grammar.

This is the innermost layer. It imports nothing else from speck, so every other
module can depend on it without cycles (CONV-CODE-001).

implements: REQ-CHECK-016@1, REQ-DERIVED-001@2, REQ-DERIVED-002@1, REQ-LOOP-002@1, REQ-PARSE-001@3, REQ-PARSE-003@1
implements: REQ-PARSE-008@1
implements: DES-DOMAIN_MODEL, DES-MODEL, DES-MODEL-001@1
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import Enum


class Kind(str, Enum):
    """Every kind of item speck knows.

    The value is the name used in JSON output, so agents can rely on it.

    implements: DES-DOMAIN_MODEL
    """

    REQUIREMENT = "requirement"
    SCENARIO = "scenario"
    QUALITY = "quality"
    CONVENTION = "convention"
    DECISION = "decision"
    DESIGN = "design"
    CHANGE = "change"
    TEST_PLAN = "test-plan"
    TEST_CASE = "test-case"
    GOAL = "goal"
    DERIVED = "derived"


# WHY one NAME rule for every kind: one grammar, KIND[-NAME][-NUMBERS], so a
# tool can split any ID on "-" without knowing its kind (ADR-0019).
NAME_PATTERN = r"[A-Z][A-Z0-9_]*"

# WHY one ordered table: the same patterns serve kind detection, ID search in
# prose and validation, so they can never disagree. Order matters: the more
# specific child patterns (scenario, test case) must be tried before parents.
# implements: REQ-PARSE-001@3
# implements: DES-MODEL-001@1
_KIND_PATTERNS: tuple[tuple[Kind, str], ...] = (
    (Kind.SCENARIO, rf"REQ-{NAME_PATTERN}-\d{{3,}}\.\d+"),
    (Kind.REQUIREMENT, rf"REQ-{NAME_PATTERN}-\d{{3,}}"),
    (Kind.QUALITY, r"QUAL-\d{3,}"),
    (Kind.GOAL, r"GOAL-\d{3,}"),
    (Kind.CONVENTION, rf"CONV-{NAME_PATTERN}-\d{{3,}}"),
    (Kind.DECISION, r"ADR-\d{4,}"),
    # WHY before DESIGN: "DES-STORE-001" must never be read as a mention of
    # "DES-STORE" followed by text (DES-MODEL-001).
    (Kind.DERIVED, rf"DES-{NAME_PATTERN}-\d{{3,}}"),
    (Kind.DESIGN, rf"DES-{NAME_PATTERN}"),
    # WHY the date last: it is the NUMBERS part of the grammar, and it keeps two
    # branches from picking the same change ID (ADR-0019).
    (Kind.CHANGE, rf"CHG-{NAME_PATTERN}-\d{{8}}"),
    (Kind.TEST_CASE, r"TP-\d{4,}\.\d+"),
    (Kind.TEST_PLAN, r"TP-\d{4,}"),
)

_ANY_ID = "|".join(f"(?:{pattern})" for _kind, pattern in _KIND_PATTERNS)

# WHY the lookarounds: stop "XREQ-A-001" or "REQ-A-0011x" from matching a prefix.
ID_PATTERN = re.compile(rf"(?<![A-Za-z0-9_-])(?P<id>{_ANY_ID})(?:@(?P<rev>\d+))?(?![A-Za-z0-9_])")

_FULL_MATCHERS = tuple((kind, re.compile(rf"{pattern}\Z")) for kind, pattern in _KIND_PATTERNS)

# Statuses that mean "this item no longer stands". Links into them are errors.
RETIRED_STATUSES = frozenset({"removed", "superseded", "rejected", "dropped"})

# Relations that point from one spec item to another, as written in front matter
# or status lines. Code and test tags use IMPLEMENTS and VERIFIES.
LINK_KEYS = (
    "satisfies",
    "decisions",
    "affects",
    "adds",
    "modifies",
    "removes",
    "covers",
    "from",
    "superseded-by",
    "serves",
)
IMPLEMENTS = "implements"
VERIFIES = "verifies"
# WHY its own relation: a doc page explains an item but does not build it (REQ-PARSE-010).
DOCUMENTS = "documents"
MENTIONS = "mentions"

# Who settled a decision, as an ADR's front matter records it (ADR-0018). An
# agent's decision stays in the user's inbox until they confirm it, which turns
# the value into DECIDED_BY_USER. A missing key means the user decided.
DECIDED_BY = "decided-by"
DECIDED_BY_AGENT = "agent"
DECIDED_BY_USER = "user"


def is_agent_decision(item: Item) -> bool:
    """Tell whether an agent settled this decision and the user has not confirmed it yet.

    Args:
        item: Any item; only accepted decisions can qualify.

    Returns:
        True for an accepted ADR whose front matter says ``decided-by: agent``.

    implements: REQ-LOOP-003@3, REQ-LOOP-004@2
    """
    return (
        item.kind is Kind.DECISION
        and item.status == "accepted"
        and item.fields.get(DECIDED_BY, "").strip().lower() == DECIDED_BY_AGENT
    )


DEFAULT_STATUS = {
    Kind.DECISION: "open",
    Kind.CHANGE: "draft",
}


def kind_of(item_id: str) -> Kind | None:
    """Return the kind of a well-formed ID, or None.

    Args:
        item_id: An ID such as ``REQ-TASK-007``, without a revision pin.

    Returns:
        The matching Kind, or None when the text is not a well-formed ID.

    implements: REQ-PARSE-001@3

    >>> kind_of("REQ-TASK-007").value
    'requirement'
    >>> kind_of("REQ-TASK-007.2").value
    'scenario'
    >>> kind_of("TP-0002.1").value
    'test-case'
    >>> kind_of("REQ-TASK-7") is None
    True
    >>> [kind_of(i).value for i in ("DES-DOMAIN_MODEL", "DES-DOMAIN_MODEL-002", "CHG-LATE_COMPLETION-20261210")]
    ['design', 'derived', 'change']
    >>> [kind_of(i) for i in ("ADR-FOO", "DES-parser", "DES-PARSER.R2", "CHG-2026-12-10-late")]
    [None, None, None, None]
    """
    for kind, matcher in _FULL_MATCHERS:
        if matcher.match(item_id):
            return kind
    return None


# Kinds whose items have no status or revision of their own: they share their parent's.
INHERITING_KINDS = frozenset({Kind.SCENARIO, Kind.TEST_CASE})


def parent_id_of(item_id: str) -> str | None:
    """Return the parent of a scenario, test case or derived requirement, else None.

    implements: REQ-DERIVED-001@2

    Args:
        item_id: Any well-formed ID.

    Returns:
        The ID without its ``.n`` suffix for scenarios and test cases, or without
        its ``-NNN`` suffix for a derived requirement; else None.

    >>> parent_id_of("REQ-TASK-007.2")
    'REQ-TASK-007'
    >>> parent_id_of("DES-STORE-001")
    'DES-STORE'
    >>> parent_id_of("REQ-TASK-007") is None
    True
    """
    kind = kind_of(item_id)
    if kind in (Kind.SCENARIO, Kind.TEST_CASE):
        return item_id.rsplit(".", 1)[0]
    if kind is Kind.DERIVED:
        return item_id.rsplit("-", 1)[0]
    return None


def owner_id_of(item_id: str) -> str:
    """The ID whose status and revision count for ``item_id``.

    Scenarios and test cases count under their parent. A derived requirement does
    not: it is a promise of its own with its own ``rev``; its design only holds it.

    Args:
        item_id: Any item ID.

    Returns:
        The parent ID for kinds that inherit status and revision, else ``item_id``.

    implements: REQ-DERIVED-002@1

    >>> owner_id_of("REQ-A-001.2"), owner_id_of("DES-STORE-001"), owner_id_of("ADR-0001")
    ('REQ-A-001', 'DES-STORE-001', 'ADR-0001')
    """
    if kind_of(item_id) in INHERITING_KINDS:
        return item_id.rsplit(".", 1)[0]
    return item_id


def split_pin(reference: str) -> tuple[str, int | None]:
    """Split "ID@rev" into its ID and revision.

    Args:
        reference: An ID with an optional ``@rev`` pin.

    Returns:
        The ID and the pinned revision, or None when there is no numeric pin.

    >>> split_pin("REQ-A-001@3")
    ('REQ-A-001', 3)
    >>> split_pin("DES-STORE")
    ('DES-STORE', None)
    """
    item_id, _sep, revision_text = reference.partition("@")
    return item_id, int(revision_text) if revision_text.isdigit() else None


def find_ids(text: str) -> Iterator[tuple[str, int | None]]:
    """Yield every (ID, pinned revision) found in free text.

    Args:
        text: Prose, a comment or a docstring.

    Yields:
        Each ID found, with its pinned revision or None.

    >>> list(find_ids("see REQ-A-001@2 and ADR-0004, not REQ-A-1"))
    [('REQ-A-001', 2), ('ADR-0004', None)]
    """
    for match in ID_PATTERN.finditer(text):
        revision_text = match.group("rev")
        yield match.group("id"), int(revision_text) if revision_text else None


# WHY this order: it is the graph's group order, from why (goals) to how (designs,
# decisions) to rules and history, so every list reads the same way (REQ-CHECK-016).
KIND_ORDER = ("GOAL", "REQ", "DES", "ADR", "TP", "CONV", "QUAL", "CHG")

IdSortKey = tuple[int, str, tuple[int, ...], int]
_NUMBERS = re.compile(r"[0-9]+(?:\.[0-9]+)*")


def id_sort_key(reference: str) -> IdSortKey:
    """Return the key that puts IDs in ID order: kind, NAME, NUMBERS as numbers, pin.

    Args:
        reference: A well-formed ID with an optional ``@rev`` pin.

    Returns:
        A tuple that sorts in ID order; an unknown kind sorts last.

    implements: REQ-CHECK-016@1

    >>> sorted(["REQ-A-010@1", "DES-STORE", "REQ-A-002@1", "ADR-0001", "DES-STORE-001@1"], key=id_sort_key)
    ['REQ-A-002@1', 'REQ-A-010@1', 'DES-STORE', 'DES-STORE-001@1', 'ADR-0001']
    >>> id_sort_key("DES-V2"), id_sort_key("ADR-0004")
    ((2, 'V2', (), 0), (3, '', (4,), 0))
    """
    item_id, revision = split_pin(reference)
    kind, _, rest = item_id.partition("-")
    head, _, last = rest.rpartition("-")
    # WHY test the last part: a NAME may end in a digit (DES-V2), NUMBERS never hold letters.
    name, numbers = (head, last) if _NUMBERS.fullmatch(last) else (rest, "")
    rank = KIND_ORDER.index(kind) if kind in KIND_ORDER else len(KIND_ORDER)
    number_key = tuple(int(part) for part in numbers.split(".")) if numbers else ()
    return rank, name, number_key, revision or 0


def kind_prefix(reference: str) -> str:
    """Return the KIND part of an ID, such as ``REQ`` for ``REQ-A-001.2@1``.

    implements: REQ-CHECK-016@1
    """
    return reference.partition("-")[0]


@dataclass(frozen=True, order=True)
class Source:
    """Where something was written: a repo-relative path and a 1-based line.

    Findings and links carry it so every message can point at the exact place.

    Attributes:
        path: Repo-relative file path.
        line: 1-based line number, or 0 when the whole file is meant.
    """

    path: str
    line: int = 0

    def __str__(self) -> str:
        """Format as ``path:line``, or just the path when there is no line."""
        return f"{self.path}:{self.line}" if self.line else self.path


@dataclass(frozen=True)
class Item:
    """One thing with a speck ID. See the domain model for kinds and statuses.

    Attributes:
        id: The item's ID.
        kind: What sort of item it is.
        title: Human title.
        status: Lifecycle status, such as ``active`` or ``removed``.
        source: Where it is defined.
        rev: Revision number; scenarios share their parent's.
        parent_id: ID of the requirement or test plan that owns it, if any.
        fields: Extra key/value lines from the item's status line or front matter.
        sections: Level-2 headings, for file-level items.

    implements: DES-DOMAIN_MODEL
    """

    id: str
    kind: Kind
    title: str
    status: str
    source: Source
    rev: int = 1
    parent_id: str | None = None
    fields: dict[str, str] = field(default_factory=dict, compare=False, hash=False)
    # WHY: decisions are checked for required sections (REQ-CHECK-007), so
    # file-level items remember their "## " headings.
    sections: tuple[str, ...] = ()

    @property
    def is_retired(self) -> bool:
        """True when the status means the item no longer stands."""
        return self.status in RETIRED_STATUSES


@dataclass(frozen=True)
class Link:
    """A reference to an ID. ``source_id`` is None for links from code and tests.

    Attributes:
        relation: The link kind, such as ``satisfies`` or ``implements``.
        target_id: The ID that is pointed at.
        source: Where the reference is written.
        source_id: The item that holds the reference, or None for code and tests.
        pinned_rev: The revision the reference was written against, if pinned.

    implements: DES-DOMAIN_MODEL
    """

    relation: str
    target_id: str
    source: Source
    source_id: str | None = None
    pinned_rev: int | None = None


@dataclass(frozen=True)
class Marker:
    """Something in the docs that needs attention, such as NEEDS CLARIFICATION.

    Attributes:
        kind: Marker name used as the finding rule.
        text: The marker's text.
        source: Where it is written.
        item_id: The item whose section holds it, if any.

    implements: DES-DOMAIN_MODEL
    """

    kind: str
    text: str
    source: Source
    # WHY: a question blocks only the item whose section holds it (REQ-LOOP-002).
    item_id: str | None = None


class Level(str, Enum):
    """How serious a finding is: error, warning or info."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


_LEVEL_ORDER = {Level.ERROR: 0, Level.WARNING: 1, Level.INFO: 2}


@dataclass(frozen=True)
class Finding:
    """One problem reported by a rule.

    Attributes:
        rule: Name of the rule that raised it.
        level: Severity.
        message: What is wrong, in plain words.
        source: Where the problem is.
        item_id: The item it concerns, if any.

    implements: DES-DOMAIN_MODEL
    """

    rule: str
    level: Level
    message: str
    source: Source
    item_id: str | None = None

    def sort_key(self) -> tuple[int, Source, str]:
        """Sort key that puts the most severe findings first, then by place and rule."""
        return (_LEVEL_ORDER[self.level], self.source, self.rule)


@dataclass
class Repo:
    """Everything parsed from one repository. Built once, then only read.

    WHY ``definitions`` beside ``items``: an ID defined twice must be reported,
    not silently overwritten, so every definition site is kept.

    implements: DES-DOMAIN_MODEL
    """

    items: dict[str, Item] = field(default_factory=dict)
    definitions: dict[str, list[Source]] = field(default_factory=lambda: defaultdict(list))
    links: list[Link] = field(default_factory=list)
    markers: list[Marker] = field(default_factory=list)
    code_files: list[str] = field(default_factory=list)
    test_files: list[str] = field(default_factory=list)
    spec_files: list[str] = field(default_factory=list)
    doc_files: list[str] = field(default_factory=list)
    # WHY not markers: a marker is a question that blocks work; a wrapped tag is a
    # typo that only the check reports (REQ-CHECK-012).
    wrapped_tags: list[Source] = field(default_factory=list)
    long_tags: list[Source] = field(default_factory=list)
    unsorted_ids: list[Source] = field(default_factory=list)

    def add_item(self, item: Item) -> None:
        """Record an item; the first definition wins and all sites are kept.

        Args:
            item: The item just parsed.
        """
        self.definitions[item.id].append(item.source)
        self.items.setdefault(item.id, item)

    def item(self, item_id: str) -> Item | None:
        """Return the item with this ID, or None."""
        return self.items.get(item_id)

    def links_to(self, item_id: str) -> list[Link]:
        """Return every link that points at ``item_id``."""
        return [link for link in self.links if link.target_id == item_id]

    def links_from(self, item_id: str) -> list[Link]:
        """Return every link written inside the item ``item_id``."""
        return [link for link in self.links if link.source_id == item_id]

    def children(self, item_id: str) -> list[Item]:
        """Return the scenarios or test cases owned by ``item_id``, in file order."""
        return sorted(
            (item for item in self.items.values() if item.parent_id == item_id),
            key=lambda item: item.source,
        )

    def current_rev(self, item_id: str) -> int | None:
        """Revision that pins on ``item_id`` are compared with.

        Scenarios and test cases have no revision of their own: they share their
        parent's (see the domain model, Revisions).

        Args:
            item_id: The pinned target.

        Returns:
            The current revision, or None when the item does not exist.

        implements: REQ-CHECK-008@1
        """
        item = self.items.get(item_id)
        if item is None:
            return None
        owner = self.items.get(owner_id_of(item_id), item)
        return owner.rev

    def items_of(self, *kinds: Kind) -> list[Item]:
        """Return the items of the given kinds, sorted by ID."""
        return sorted((item for item in self.items.values() if item.kind in kinds), key=lambda item: item.id)
