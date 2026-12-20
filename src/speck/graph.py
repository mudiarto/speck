"""The spec as a graph of nodes and typed edges, for terminal viewers.

Logic layer. Pure: turns a Repo plus the requirement flags into one document
that ``speck-browse`` and later viewers read instead of parsing spec files.

implements: REQ-GRAPH-001@1, REQ-GRAPH-002@1, REQ-GRAPH-003@1, REQ-GRAPH-004@1, REQ-GRAPH-005@1, REQ-GRAPH-006@1
implements: REQ-GRAPH-007@1
implements: DES-GRAPH, DES-GRAPH-001@1, DES-GRAPH-002@1, DES-GRAPH-003@1
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any

from speck.model import IMPLEMENTS, VERIFIES, Kind, Link, Repo, split_pin

CODE_KIND = "code"
TEST_KIND = "test"

# WHY numbered text: viewers sort groups as plain strings, so the layer order lives
# in the data and no viewer needs its own table.
# implements: REQ-GRAPH-004@1
GROUP_OF: dict[str, str] = {
    Kind.GOAL.value: "1-GOAL",
    Kind.REQUIREMENT.value: "2-REQ",
    Kind.SCENARIO.value: "2-REQ",
    Kind.DESIGN.value: "3-DES",
    Kind.DERIVED.value: "3-DES",
    Kind.DECISION.value: "4-ADR",
    Kind.TEST_PLAN.value: "5-TP",
    Kind.TEST_CASE.value: "5-TP",
    CODE_KIND: "6-CODE",
    TEST_KIND: "6-CODE",
    Kind.CONVENTION.value: "7-CONV",
    Kind.QUALITY.value: "8-QUAL",
    Kind.CHANGE.value: "9-CHG",
}
_OPEN_DECISIONS = frozenset({"open", "proposed"})
_TAG_RELATIONS = frozenset({IMPLEMENTS, VERIFIES})


@dataclass(frozen=True)
class Node:
    """One thing a viewer can list and open.

    Attributes:
        id: The item ID, or the repo-relative path for a code or test file.
        kind: An item kind value, ``code`` or ``test``.
        title: Human title; a file's path for code and tests.
        group: Numbered group such as ``2-REQ``; sorts in layer order.
        file: Repo-relative file to open.
        line: 1-based line to open at.
        state: Requirement state, or None for anything else.
        flags: Every condition that holds for an active requirement.
        open_question: True when a marker or an open decision is here.

    implements: REQ-GRAPH-002@1
    """

    id: str
    kind: str
    title: str
    group: str
    file: str
    line: int
    state: str | None = None
    flags: tuple[str, ...] = ()
    open_question: bool = False


@dataclass(frozen=True, order=True)
class Edge:
    """A typed link between two nodes.

    Attributes:
        source: Node ID the link is written in.
        target: Node ID it points at.
        relation: Link kind, such as ``satisfies`` or ``implements``.

    implements: REQ-GRAPH-003@1
    """

    source: str
    target: str
    relation: str


@dataclass(frozen=True)
class Graph:
    """All nodes (sorted by group, ID) and edges (sorted) of one repo.

    Attributes:
        nodes: The nodes.
        edges: The edges; every end is a node ID.

    implements: REQ-GRAPH-001@1
    """

    nodes: tuple[Node, ...]
    edges: tuple[Edge, ...]


def _item_nodes(repo: Repo, states: Mapping[str, str], flags: Mapping[str, tuple[str, ...]]) -> list[Node]:
    """Return one node per spec item, with state, flags and open-question badge.

    implements: REQ-GRAPH-005@1, REQ-GRAPH-006@1
    """
    marked = {marker.item_id for marker in repo.markers if marker.item_id}
    nodes = []
    for item in repo.items.values():
        kind = item.kind.value
        question = item.id in marked or (item.kind is Kind.DECISION and item.status in _OPEN_DECISIONS)
        nodes.append(
            Node(
                item.id,
                kind,
                item.title,
                GROUP_OF[kind],
                item.source.path,
                item.source.line,
                states.get(item.id),
                flags.get(item.id, ()),
                question,
            )
        )
    return nodes


def _file_nodes(repo: Repo) -> list[Node]:
    """Return one node per code or test file that carries an ID tag, at its first tag."""
    first_line: dict[str, int] = {}
    for link in repo.links:
        if link.source_id is None and link.relation in _TAG_RELATIONS:
            path = link.source.path
            first_line[path] = min(link.source.line, first_line.get(path, link.source.line))
    tests = set(repo.test_files)
    return [
        Node(path, kind := (TEST_KIND if path in tests else CODE_KIND), path, GROUP_OF[kind], path, line)
        for path, line in first_line.items()
    ]


def _link_sources(repo: Repo, link: Link) -> list[str]:
    """Return the node IDs a link is written from.

    WHY: a ``serves`` in a capability file's front matter has no item of its own,
    so it counts for every requirement in that file. Other links from a file are
    code or test tags, and the file is the node.

    implements: DES-GRAPH-003@1
    """
    if link.source_id:
        return [link.source_id]
    if link.relation == "serves":
        return [item.id for item in repo.items_of(Kind.REQUIREMENT) if item.source.path == link.source.path]
    return [link.source.path]


def build_graph(repo: Repo, states: Mapping[str, str], flags: Mapping[str, tuple[str, ...]]) -> Graph:
    """Build the graph of a repo (REQ-GRAPH-001).

    WHY an edge to a missing node is dropped, not an error: ``speck check`` is the
    place that reports a broken link, and the viewer must still open so the
    broken link can be found (DES-GRAPH-002).

    Args:
        repo: The parsed repository.
        states: Requirement ID to state, from ``progress.requirement_states``.
        flags: Requirement ID to flags, from ``progress.requirement_flags``.

    Returns:
        The graph, sorted so the same spec always gives the same document (DES-GRAPH-001).

    implements: REQ-GRAPH-001@1, REQ-GRAPH-003@1, REQ-GRAPH-007@1
    implements: DES-GRAPH-001@1, DES-GRAPH-002@1
    """
    nodes = {node.id: node for node in _item_nodes(repo, states, flags) + _file_nodes(repo)}
    edges = set()
    for link in repo.links:
        target = split_pin(link.target_id)[0]
        for source in _link_sources(repo, link):
            if source in nodes and target in nodes:
                edges.add(Edge(source, target, link.relation))
    return Graph(
        tuple(sorted(nodes.values(), key=lambda node: (node.group, node.id))),
        tuple(sorted(edges)),
    )


def graph_to_dict(graph: Graph) -> dict[str, list[dict[str, Any]]]:
    """Return the JSON form: ``{"nodes": [...], "edges": [...]}``.

    Args:
        graph: The graph to write out.

    Returns:
        Plain dicts and lists, ready for ``json.dumps``.

    implements: REQ-GRAPH-001@1
    """
    return {
        "nodes": [{**asdict(node), "flags": list(node.flags)} for node in graph.nodes],
        "edges": [asdict(edge) for edge in graph.edges],
    }
