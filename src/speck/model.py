"""Domain model: items, links, findings and the ID grammar.

This is the innermost layer. It imports nothing else from speck, so every other
module can depend on it without cycles (CONV-CODE-001).

implements: DES-model, DES-domain-model, REQ-PARSE-001@2, REQ-PARSE-003@1, REQ-PARSE-008@1, REQ-LOOP-002@1, REQ-DERIVED-001@1, REQ-DERIVED-002@1, DES-model.R1@1
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import Enum


class Kind(str, Enum):
    """Every kind of item speck knows. The value is the name used in JSON output."""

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


# WHY one ordered table: the same patterns serve kind detection, ID search in
# prose and validation, so they can never disagree. Order matters: the more
# specific child patterns (scenario, test case) must be tried before parents.
_KIND_PATTERNS: tuple[tuple[Kind, str], ...] = (
    (Kind.SCENARIO, r"REQ-[A-Z][A-Z0-9]*-\d{3,}\.\d+"),
    (Kind.REQUIREMENT, r"REQ-[A-Z][A-Z0-9]*-\d{3,}"),
    (Kind.QUALITY, r"QUAL-\d{3,}"),
    (Kind.GOAL, r"GOAL-\d{3,}"),
    (Kind.CONVENTION, r"CONV-[A-Z][A-Z0-9]*-\d{3,}"),
    (Kind.DECISION, r"ADR-\d{4,}"),
    # WHY before DESIGN: "DES-store.R1" must never be read as a mention of
    # "DES-store" followed by text (DES-model.R1).
    (Kind.DERIVED, r"DES-[a-z0-9]+(?:-[a-z0-9]+)*\.R\d+"),
    (Kind.DESIGN, r"DES-[a-z0-9]+(?:-[a-z0-9]+)*"),
    (Kind.CHANGE, r"CHG-\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*"),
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
MENTIONS = "mentions"

DEFAULT_STATUS = {
    Kind.DECISION: "open",
    Kind.CHANGE: "draft",
}


def kind_of(item_id: str) -> Kind | None:
    """Return the kind of a well-formed ID, or None.

    >>> kind_of("REQ-TASK-007").value
    'requirement'
    >>> kind_of("REQ-TASK-007.2").value
    'scenario'
    >>> kind_of("TP-0002.1").value
    'test-case'
    >>> kind_of("REQ-TASK-7") is None
    True
    """
    for kind, matcher in _FULL_MATCHERS:
        if matcher.match(item_id):
            return kind
    return None


# Kinds whose items have no status or revision of their own: they share their parent's.
INHERITING_KINDS = frozenset({Kind.SCENARIO, Kind.TEST_CASE})


def parent_id_of(item_id: str) -> str | None:
    """Return the parent of a scenario, test case or derived requirement, else None.

    implements: REQ-DERIVED-001@1

    >>> parent_id_of("REQ-TASK-007.2")
    'REQ-TASK-007'
    >>> parent_id_of("DES-store.R1")
    'DES-store'
    >>> parent_id_of("REQ-TASK-007") is None
    True
    """
    if kind_of(item_id) in (Kind.SCENARIO, Kind.TEST_CASE, Kind.DERIVED):
        return item_id.rsplit(".", 1)[0]
    return None


def owner_id_of(item_id: str) -> str:
    """The ID whose status and revision count for ``item_id``.

    implements: REQ-DERIVED-002@1

    WHY not the parent for derived requirements: a derived requirement is a
    promise of its own with its own ``rev``; its design only holds it.

    >>> owner_id_of("REQ-A-001.2"), owner_id_of("DES-store.R1"), owner_id_of("ADR-0001")
    ('REQ-A-001', 'DES-store.R1', 'ADR-0001')
    """
    if kind_of(item_id) in INHERITING_KINDS:
        return item_id.rsplit(".", 1)[0]
    return item_id


def split_pin(reference: str) -> tuple[str, int | None]:
    """Split "ID@rev" into its ID and revision.

    >>> split_pin("REQ-A-001@3")
    ('REQ-A-001', 3)
    >>> split_pin("DES-store")
    ('DES-store', None)
    """
    item_id, _sep, revision_text = reference.partition("@")
    return item_id, int(revision_text) if revision_text.isdigit() else None


def find_ids(text: str) -> Iterator[tuple[str, int | None]]:
    """Yield every (ID, pinned revision) found in free text.

    >>> list(find_ids("see REQ-A-001@2 and ADR-0004, not REQ-A-1"))
    [('REQ-A-001', 2), ('ADR-0004', None)]
    """
    for match in ID_PATTERN.finditer(text):
        revision_text = match.group("rev")
        yield match.group("id"), int(revision_text) if revision_text else None


@dataclass(frozen=True, order=True)
class Source:
    """Where something was written: a repo-relative path and a 1-based line."""

    path: str
    line: int = 0

    def __str__(self) -> str:
        return f"{self.path}:{self.line}" if self.line else self.path


@dataclass(frozen=True)
class Item:
    """One thing with a speck ID. See the domain model for kinds and statuses."""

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
        return self.status in RETIRED_STATUSES


@dataclass(frozen=True)
class Link:
    """A reference to an ID. ``source_id`` is None for links from code and tests."""

    relation: str
    target_id: str
    source: Source
    source_id: str | None = None
    pinned_rev: int | None = None


@dataclass(frozen=True)
class Marker:
    """Something in the docs that needs attention, such as NEEDS CLARIFICATION."""

    kind: str
    text: str
    source: Source
    # WHY: a question blocks only the item whose section holds it (REQ-LOOP-002).
    item_id: str | None = None


class Level(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


_LEVEL_ORDER = {Level.ERROR: 0, Level.WARNING: 1, Level.INFO: 2}


@dataclass(frozen=True)
class Finding:
    """One problem reported by a rule."""

    rule: str
    level: Level
    message: str
    source: Source
    item_id: str | None = None

    def sort_key(self) -> tuple[int, Source, str]:
        return (_LEVEL_ORDER[self.level], self.source, self.rule)


@dataclass
class Repo:
    """Everything parsed from one repository. Built once, then only read.

    WHY ``definitions`` beside ``items``: an ID defined twice must be reported,
    not silently overwritten, so every definition site is kept.
    """

    items: dict[str, Item] = field(default_factory=dict)
    definitions: dict[str, list[Source]] = field(default_factory=lambda: defaultdict(list))
    links: list[Link] = field(default_factory=list)
    markers: list[Marker] = field(default_factory=list)
    code_files: list[str] = field(default_factory=list)
    test_files: list[str] = field(default_factory=list)

    def add_item(self, item: Item) -> None:
        self.definitions[item.id].append(item.source)
        self.items.setdefault(item.id, item)

    def item(self, item_id: str) -> Item | None:
        return self.items.get(item_id)

    def links_to(self, item_id: str) -> list[Link]:
        return [link for link in self.links if link.target_id == item_id]

    def links_from(self, item_id: str) -> list[Link]:
        return [link for link in self.links if link.source_id == item_id]

    def children(self, item_id: str) -> list[Item]:
        return sorted(
            (item for item in self.items.values() if item.parent_id == item_id),
            key=lambda item: item.source,
        )

    def current_rev(self, item_id: str) -> int | None:
        """Revision that pins on ``item_id`` are compared with.

        Scenarios and test cases have no revision of their own: they share their
        parent's (see the domain model, Revisions).
        """
        item = self.items.get(item_id)
        if item is None:
            return None
        owner = self.items.get(owner_id_of(item_id), item)
        return owner.rev

    def items_of(self, *kinds: Kind) -> list[Item]:
        return sorted((item for item in self.items.values() if item.kind in kinds), key=lambda item: item.id)
