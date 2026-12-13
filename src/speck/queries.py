"""Read-only questions over a Repo: trace, context, matrix, impact, index export.

Logic layer. Every function returns data; the commands decide how to print it
(DES-QUERIES).

implements: REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-008@1, REQ-DERIVED-009@1, REQ-PARSE-006@1, REQ-TRACE-001@1
implements: REQ-TRACE-002@2, REQ-TRACE-003@1
implements: DES-QUERIES
"""

from __future__ import annotations

import fnmatch
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass
from typing import Any

from speck.config import Config
from speck.model import IMPLEMENTS, MENTIONS, VERIFIES, Item, Kind, Link, Repo
from speck.parse import read_markdown

ReadText = Callable[[str], str]

_CONTEXT_KINDS = frozenset({Kind.DESIGN, Kind.DECISION, Kind.CONVENTION, Kind.QUALITY, Kind.GOAL})


# =============================================================================
# Trace
# =============================================================================


@dataclass(frozen=True)
class Trace:
    """Everything connected to one item.

    Attributes:
        item: The traced item.
        children: Its scenarios or test cases.
        outgoing: Links written inside the item.
        incoming: Links that point at the item or its children.

    implements: REQ-TRACE-001@1
    """

    item: Item
    children: list[Item]
    outgoing: list[Link]
    incoming: list[Link]


def trace(repo: Repo, item_id: str) -> Trace | None:
    """Everything connected to one ID, or None when the ID is unknown.

    WHY incoming links include the children's: tests verify scenarios, and
    someone tracing a requirement wants to see those tests too.

    Args:
        repo: The parsed repository.
        item_id: The ID to trace.

    Returns:
        The Trace, or None when the ID is unknown.

    implements: REQ-TRACE-001@1
    """
    item = repo.item(item_id)
    if item is None:
        return None
    children = repo.children(item_id)
    watched_ids = {item_id, *(child.id for child in children)}
    incoming = sorted(
        (link for link in repo.links if link.target_id in watched_ids), key=lambda link: (link.relation, link.source)
    )
    outgoing = sorted(repo.links_from(item_id), key=lambda link: (link.relation, link.target_id))
    return Trace(item, children, outgoing, incoming)


# =============================================================================
# Context for agents
# =============================================================================


def section_text(text: str, start_line: int) -> str:
    """Cut the section that starts at ``start_line`` (1-based heading line).

    The section ends before the next heading of the same or a higher level, so
    a requirement keeps its scenarios but not the next requirement. Headings come
    from the parser, so both agree on what is code (ADR-0005).

    Args:
        text: The whole file.
        start_line: 1-based line of the section's heading.

    Returns:
        The section text, trimmed; the whole file when no heading starts there.

    implements: REQ-TRACE-002@2

    >>> doc = "## A\\nx\\n### A.1\\ny\\n## B\\nz"
    >>> section_text(doc, 1)
    '## A\\nx\\n### A.1\\ny'
    """
    lines = text.splitlines()
    headings = read_markdown(text).headings
    start = next((heading for heading in headings if heading.line == start_line), None)
    if start is None:
        return text.strip()
    end_line = next(
        (heading.line for heading in headings if heading.line > start_line and heading.level <= start.level),
        len(lines) + 1,
    )
    return "\n".join(lines[start_line - 1 : end_line - 1]).strip()


def _item_text(item: Item, read_text: ReadText) -> str:
    """Return the text that defines an item: the whole file or just its section."""
    text = read_text(item.source.path)
    if item.kind in (Kind.DESIGN, Kind.DECISION, Kind.CHANGE, Kind.TEST_PLAN):
        return text.strip()  # WHY: file-level items are the whole file
    return section_text(text, item.source.line)


def file_goal_ids(repo: Repo, item: Item) -> list[str]:
    """Goals served by the file that holds ``item`` (capability front matter).

    WHY: a capability usually serves a goal as a whole, so its requirements
    inherit the goal without repeating it on every one.

    Args:
        repo: The parsed repository.
        item: Any item; its file decides the goals.

    Returns:
        The goal IDs named by ``serves`` in that file's front matter.

    implements: REQ-PARSE-008@1, REQ-TRACE-002@2
    """
    return [
        link.target_id
        for link in repo.links
        if link.relation == "serves" and link.source_id is None and link.source.path == item.source.path
    ]


def context(repo: Repo, item_ids: list[str], read_text: ReadText) -> str:
    """Markdown bundle an agent needs for ``item_ids``.

    Each item comes first, then its designs, decisions, conventions and qualities,
    each once, then pointers to the code and test files that name them.

    Args:
        repo: The parsed repository.
        item_ids: The IDs to bundle; unknown IDs are skipped.
        read_text: Reads a repo-relative file.

    Returns:
        The bundle, ending with a newline, or an empty string when nothing matched.

    implements: REQ-DERIVED-009@1, REQ-TRACE-002@2
    """
    primary: list[Item] = []
    related: list[Item] = []
    seen: set[str] = set()
    for item_id in item_ids:
        item = repo.item(item_id)
        if item is None or item.id in seen:
            continue
        seen.add(item.id)
        primary.append(item)
    for item in primary:
        watched_ids = {item.id, *(child.id for child in repo.children(item.id))}
        if item.parent_id:
            watched_ids.add(item.parent_id)
        neighbour_ids = [link.target_id for link in repo.links if link.source_id in watched_ids]
        neighbour_ids += [link.source_id for link in repo.links if link.target_id in watched_ids and link.source_id]
        neighbour_ids += file_goal_ids(repo, item)
        # WHY any kind: a derived requirement only makes sense next to the
        # promise or decision it comes from (REQ-DERIVED-009).
        origin_ids = (
            {link.target_id for link in repo.links_from(item.id) if link.relation == "from"}
            if item.kind is Kind.DERIVED
            else set()
        )
        for origin_id in sorted(origin_ids):
            origin = repo.item(origin_id)
            if origin and origin.id not in seen:
                seen.add(origin.id)
                related.append(origin)
        for neighbour_id in neighbour_ids:
            neighbour = repo.item(neighbour_id)
            if neighbour and neighbour.kind in _CONTEXT_KINDS and neighbour.id not in seen and not neighbour.is_retired:
                seen.add(neighbour.id)
                related.append(neighbour)
    parts = [f"<!-- {item.id} from {item.source} -->\n{_item_text(item, read_text)}" for item in primary]
    parts += [f"<!-- related {item.id} from {item.source} -->\n{_item_text(item, read_text)}" for item in related]
    # WHY file pointers and not file contents: code is large, and the agent can
    # open what it needs; the spec text above is what it cannot guess.
    primary_ids = {item.id for item in primary} | {child.id for item in primary for child in repo.children(item.id)}
    code_paths = sorted(
        {link.source.path for link in repo.links if link.target_id in primary_ids and link.relation == IMPLEMENTS}
    )
    test_paths = sorted(
        {link.source.path for link in repo.links if link.target_id in primary_ids and link.relation == VERIFIES}
    )
    if code_paths or test_paths:
        listing = [f"- code: `{path}`" for path in code_paths] + [f"- test: `{path}`" for path in test_paths]
        parts.append("<!-- files linked to these items -->\n" + "\n".join(listing))
    return "\n\n".join(parts) + ("\n" if parts else "")


# =============================================================================
# Coverage matrix
# =============================================================================


@dataclass(frozen=True)
class MatrixRow:
    """One line of the coverage matrix.

    Attributes:
        id: Requirement or quality ID.
        title: Its title.
        status: Its status.
        rev: Its revision.
        designs: IDs of designs that satisfy it.
        tests: Test files that verify it.
        code: Code files that implement it.

    implements: REQ-TRACE-003@1
    """

    id: str
    title: str
    status: str
    rev: int
    designs: list[str]
    tests: list[str]
    code: list[str]


def matrix(repo: Repo) -> list[MatrixRow]:
    """One row per requirement and quality requirement.

    Args:
        repo: The parsed repository.

    Returns:
        The rows, sorted by ID.

    implements: REQ-TRACE-003@1
    """
    test_files = set(repo.test_files)
    rows: list[MatrixRow] = []
    for requirement in repo.items_of(Kind.REQUIREMENT, Kind.QUALITY):
        watched_ids = {requirement.id, *(child.id for child in repo.children(requirement.id))}
        related_links = [link for link in repo.links if link.target_id in watched_ids]
        designs = sorted({link.source_id for link in related_links if link.relation == "satisfies" and link.source_id})
        tests = sorted(
            {link.source.path for link in related_links if link.relation == VERIFIES and link.source.path in test_files}
        )
        code = sorted({link.source.path for link in related_links if link.relation == IMPLEMENTS})
        rows.append(
            MatrixRow(requirement.id, requirement.title, requirement.status, requirement.rev, designs, tests, code)
        )
    return rows


# =============================================================================
# Impact of a change
# =============================================================================


@dataclass(frozen=True)
class ImpactEntry:
    """One place that must be revisited because a change touches its target.

    Attributes:
        path: Repo-relative file.
        line: 1-based line of the reference.
        relation: The link kind.
        target_id: The changed ID that is referenced.
        pinned_rev: The pin written there, if any.
        current_rev: The target's current revision.
        reason: Why it is listed: stale-pin, unpinned or removed.
        layer: Where it sits: design, data, logic, interface, code, test, doc or spec.

    implements: REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-008@1
    """

    path: str
    line: int
    relation: str
    target_id: str
    pinned_rev: int | None
    current_rev: int | None
    reason: str  # "stale-pin", "unpinned" or "removed"
    layer: str  # "design", "data", "logic", "interface", "code", "test", "doc", "spec"


_LAYER_RANK = {"design": 0, "data": 1, "logic": 2, "interface": 3, "code": 4, "test": 5, "doc": 6, "spec": 7}


def _layer_of(path: str, repo: Repo, config: Config, design_paths: set[str]) -> str:
    """Name the layer a file belongs to, so impact lists follow layer order (REQ-CHANGE-002).

    Args:
        path: Repo-relative file.
        repo: The parsed repository.
        config: Supplies the layer globs.
        design_paths: Files that define designs.

    Returns:
        A layer name used to rank impact entries.
    """
    if path in design_paths:
        return "design"
    if path in repo.test_files:
        return "test"
    if path in repo.doc_files:
        return "doc"
    for layer in Config.LAYER_ORDER:
        if any(fnmatch.fnmatch(path, pattern) for pattern in config.layers.get(layer, ())):
            return layer
    return "code" if path in repo.code_files else "spec"


def impact(repo: Repo, change_id: str, config: Config) -> list[ImpactEntry] | None:
    """Links that must be revisited because ``change_id`` modifies or removes their target.

    Args:
        repo: The parsed repository.
        change_id: ID of a change item.
        config: Supplies the layer globs.

    Returns:
        Entries in layer order, or None when ``change_id`` is not a known change.

    implements: REQ-CHANGE-001@1, REQ-CHANGE-002@1, REQ-CHANGE-008@1
    """
    change = repo.item(change_id)
    if change is None or change.kind is not Kind.CHANGE:
        return None
    changed_ids = [link.target_id for link in repo.links_from(change_id) if link.relation in ("modifies", "removes")]
    design_paths = {item.source.path for item in repo.items_of(Kind.DESIGN)}
    entries: dict[tuple[str, int, str], ImpactEntry] = {}
    for changed_id in changed_ids:
        target = repo.item(changed_id)
        if target is None:
            continue
        current_rev = repo.current_rev(changed_id)
        watched_ids = {changed_id, *(child.id for child in repo.children(changed_id))}
        for link in repo.links:
            if link.target_id not in watched_ids or link.relation == MENTIONS:
                continue
            source_item = repo.item(link.source_id) if link.source_id else None
            # WHY skip changes: a change's adds/modifies lists are history, not work.
            if source_item is not None and source_item.kind is Kind.CHANGE:
                continue
            if target.is_retired:
                reason = "removed"
            elif link.pinned_rev is None:
                reason = "unpinned"
            elif current_rev is not None and link.pinned_rev < current_rev:
                reason = "stale-pin"
            else:
                continue
            layer = _layer_of(link.source.path, repo, config, design_paths)
            # WHY: an unpinned reference in prose (an ADR's affects list) cannot be
            # "moved to the new revision", so it would never clear; only designs,
            # code and tests are asked to pin.
            if reason == "unpinned" and layer == "spec":
                continue
            entry = ImpactEntry(
                link.source.path,
                link.source.line,
                link.relation,
                link.target_id,
                link.pinned_rev,
                current_rev,
                reason,
                layer,
            )
            entries.setdefault((entry.path, entry.line, entry.target_id), entry)
    return sorted(entries.values(), key=lambda entry: (_LAYER_RANK[entry.layer], entry.path, entry.line))


# =============================================================================
# Index export
# =============================================================================


def index_records(repo: Repo) -> Iterator[dict[str, object]]:
    """One JSON-ready record per item and per link (REQ-PARSE-006).

    Args:
        repo: The parsed repository.

    Yields:
        A dict per item, then a dict per link, each with a ``type`` key.

    implements: REQ-PARSE-006@1
    """
    for item in sorted(repo.items.values(), key=lambda item: item.id):
        record: dict[str, Any] = asdict(item)
        record["kind"] = item.kind.value
        record["source"] = str(item.source)
        record["sections"] = list(item.sections)
        yield {"type": "item", **record}
    for link in repo.links:
        yield {
            "type": "link",
            "relation": link.relation,
            "target_id": link.target_id,
            "source_id": link.source_id,
            "source": str(link.source),
            "pinned_rev": link.pinned_rev,
        }
