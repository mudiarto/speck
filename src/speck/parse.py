"""Parser: turns spec Markdown, code and tests into a Repo of items and links.

Data layer. It records what is written and never judges it; judging is the job
of the rules module (DES-RULES).

implements: REQ-CHECK-012@1, REQ-CHECK-013@1, REQ-CHECK-016@1, REQ-DERIVED-001@2, REQ-DERIVED-002@1, REQ-DERIVED-012@1
implements: REQ-PARSE-001@3, REQ-PARSE-002@3, REQ-PARSE-003@1, REQ-PARSE-004@1, REQ-PARSE-007@2, REQ-PARSE-010@1
implements: DES-PARSER
implements: ADR-0005
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path

from markdown_it import MarkdownIt

from speck.config import Config
from speck.model import (
    DEFAULT_STATUS,
    DOCUMENTS,
    ID_PATTERN,
    IMPLEMENTS,
    LINK_KEYS,
    MENTIONS,
    VERIFIES,
    Item,
    Kind,
    Link,
    Marker,
    Repo,
    Source,
    find_ids,
    id_sort_key,
    kind_of,
    kind_prefix,
    parent_id_of,
    split_pin,
)

FrontMatterValue = str | list[str]

# Kinds that are defined by a whole file (front matter) rather than a heading.
FILE_KINDS = frozenset({Kind.DECISION, Kind.DESIGN, Kind.CHANGE, Kind.TEST_PLAN})

# WHY "_": a NAME joins words with "_", as in DES-DOMAIN_MODEL-002 (ADR-0019).
_DEFINING_HEADING = re.compile(r"^(?P<id>[A-Za-z0-9_.@-]+):\s*(?P<title>.*?)\s*$")
_STATUS_PAIR = re.compile(r"`(?P<key>[a-z][a-z-]*):\s*(?P<value>[^`]*)`")
_FIELD_BULLET = re.compile(r"^\s*[-*]\s+(?P<key>[a-z][a-z-]*):\s*(?P<value>.*?)\s*$")
_CLARIFICATION = re.compile(r"\[NEEDS CLARIFICATION:\s*(?P<text>[^\]]*)\]")
CODE_TAG = re.compile(rf"\b(?P<relation>{IMPLEMENTS}|{VERIFIES}):(?P<rest>.*)$")
DOC_TAG = re.compile(rf"\b(?P<relation>{DOCUMENTS}):(?P<rest>.*)$")
_YAML_KEY = re.compile(r"^(?P<key>[A-Za-z_][A-Za-z0-9_-]*):\s*(?P<value>.*)$")
_YAML_ITEM = re.compile(r"^\s+-\s+(?P<value>.*)$")


# =============================================================================
# Front matter: a deliberately small YAML subset (ADR-0002)
# =============================================================================


def _strip_comment(value: str) -> str:
    """Drop a trailing ``# comment`` (only when preceded by whitespace).

    Args:
        value: A front matter or field value.

    Returns:
        The value without its comment, trimmed.

    >>> _strip_comment("open   # open | accepted")
    'open'
    >>> _strip_comment("issue#14")
    'issue#14'
    """
    return re.split(r"\s+#", value, maxsplit=1)[0].strip()


def _scalar(value: str) -> str:
    """Return a front matter value without its comment and surrounding quotes."""
    value = _strip_comment(value)
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _inline_list(value: str) -> list[str]:
    """Parse ``[a, b]`` into ``['a', 'b']``.

    Args:
        value: An inline list such as ``[a, b]``.

    Returns:
        The non-empty items, unquoted.

    >>> _inline_list("[REQ-A-001@1, DES-X]")
    ['REQ-A-001@1', 'DES-X']
    >>> _inline_list("[]")
    []
    """
    inner = _strip_comment(value).strip()[1:-1]
    return [_scalar(part) for part in inner.split(",") if part.strip()]


@dataclass(frozen=True)
class FrontMatter:
    """The front matter block of a file: its fields and where they sit.

    Attributes:
        fields: Key to a string or list of strings.
        key_lines: 1-based line of each key, for precise findings.
        body_start_line: 1-based line number of the first body line.

    implements: REQ-PARSE-003@1
    """

    fields: dict[str, FrontMatterValue]
    key_lines: dict[str, int]  # 1-based line of each key, for precise findings
    body_start_line: int  # 1-based line number of the first body line


def parse_front_matter(text: str) -> FrontMatter:
    """Read ``---`` delimited front matter at the top of ``text``.

    A small YAML subset is enough here and avoids a YAML dependency (ADR-0002).

    Args:
        text: The whole file.

    Returns:
        The parsed block, or an empty one when there is no terminated block.

    implements: REQ-PARSE-003@1

    >>> fm = parse_front_matter("---\\nid: ADR-0001\\naffects: [REQ-A-001]\\n---\\n# T\\n")
    >>> fm.fields["id"], fm.fields["affects"], fm.body_start_line
    ('ADR-0001', ['REQ-A-001'], 5)
    >>> parse_front_matter("# No front matter\\n").fields
    {}
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return FrontMatter({}, {}, 1)
    fields: dict[str, FrontMatterValue] = {}
    key_lines: dict[str, int] = {}
    current_key: str | None = None
    for index in range(1, len(lines)):
        line = lines[index]
        if line.strip() == "---":
            return FrontMatter(fields, key_lines, index + 2)
        item_match = _YAML_ITEM.match(line)
        if item_match and current_key is not None:
            existing = fields.get(current_key)
            values = existing if isinstance(existing, list) else []
            values.append(_scalar(item_match.group("value")))
            fields[current_key] = values
            continue
        key_match = _YAML_KEY.match(line)
        if key_match:
            current_key = key_match.group("key")
            raw_value = key_match.group("value")
            key_lines[current_key] = index + 1
            if raw_value.strip().startswith("["):
                fields[current_key] = _inline_list(raw_value)
            else:
                fields[current_key] = _scalar(raw_value)
    # WHY: an unterminated block is not front matter; treat the file as plain body.
    return FrontMatter({}, {}, 1)


def _as_list(value: FrontMatterValue | None) -> list[str]:
    """Return a front matter value as a list; a plain string splits on commas."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [part.strip() for part in value.split(",") if part.strip()]


def _link_targets(values: list[str]) -> list[tuple[str, int | None]]:
    """Turn link values into (ID, pin) pairs; ``none`` and blanks mean no link.

    Args:
        values: Raw link values from front matter or a status line.

    Returns:
        One (ID, pinned revision or None) pair per real link.
    """
    return [split_pin(value) for value in values if value and value.lower() != "none"]


# =============================================================================
# Markdown structure: markdown-it-py finds it, speck reads its conventions (ADR-0005)
# =============================================================================

# WHY the commonmark preset: it is the reading every Markdown viewer agrees on;
# extensions such as tables would not change which text is code (ADR-0005).
_MARKDOWN = MarkdownIt("commonmark")

# Inline tokens whose text is an example or a private note, never prose (REQ-PARSE-007).
_NON_PROSE_INLINE = frozenset({"code_inline", "html_inline"})


@dataclass(frozen=True)
class Heading:
    """One Markdown heading.

    Attributes:
        line: 1-based line in the whole file.
        level: Heading level, 1 to 6.
        text: Raw inline source, so a title keeps its backticks.
    """

    line: int  # 1-based line in the whole file
    level: int
    text: str  # raw inline source, so a title keeps its backticks


@dataclass(frozen=True)
class MarkdownStructure:
    """What a file says, by 1-based line in the whole file.

    ``prose`` holds only text a reader sees as prose: lines in code blocks, HTML
    blocks or front matter are absent, and inline code and HTML are blanked.

    Attributes:
        headings: Every heading, in file order.
        prose: Line number to the prose text on that line.

    implements: REQ-PARSE-007@2
    """

    headings: tuple[Heading, ...]
    prose: dict[int, str]


def read_markdown(text: str) -> MarkdownStructure:
    """Find headings and prose with a CommonMark parser.

    Args:
        text: The whole Markdown file, front matter included.

    Returns:
        The headings and the prose by line, with line numbers for the whole file.

    implements: REQ-PARSE-001@3, REQ-PARSE-007@2, ADR-0005

    >>> structure = read_markdown("---\\nid: X\\n---\\n## A\\nSee `B` <!-- C --> D\\n\\n    E\\n")
    >>> [(heading.line, heading.level, heading.text) for heading in structure.headings]
    [(4, 2, 'A')]
    >>> structure.prose
    {4: 'A', 5: 'See     D'}
    """
    front_matter = parse_front_matter(text)
    offset = front_matter.body_start_line - 1
    body = "\n".join(text.splitlines()[offset:])
    tokens = _MARKDOWN.parse(body)
    headings: list[Heading] = []
    prose_parts: dict[int, list[str]] = {}
    for index, token in enumerate(tokens):
        # WHY only inline tokens: code blocks, fences and HTML blocks never have
        # them, so skipping everything else is what drops code and comments.
        if token.type != "inline" or token.map is None:
            continue
        line = token.map[0] + offset + 1
        if index > 0 and tokens[index - 1].type == "heading_open":
            headings.append(Heading(line, int(tokens[index - 1].tag[1:]), token.content.strip()))
        for child in token.children or []:
            if child.type in ("softbreak", "hardbreak"):
                line += 1
            elif child.type == "text":
                prose_parts.setdefault(line, []).append(child.content)
            elif child.type in _NON_PROSE_INLINE:
                # WHY a space: keeps the words on either side from joining into an ID.
                prose_parts.setdefault(line, []).append(" ")
                line += child.content.count("\n")
    prose = {line: "".join(parts) for line, parts in sorted(prose_parts.items())}
    return MarkdownStructure(tuple(headings), prose)


# =============================================================================
# Markdown files
# =============================================================================


@dataclass
class ParsedFile:
    """What one Markdown file yielded.

    Attributes:
        items: Items defined in the file.
        links: Links written in the file.
        markers: Open questions found in the file.
        metadata_lines: 1-based lines read as status lines or field bullets.
    """

    items: list[Item] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    markers: list[Marker] = field(default_factory=list)
    metadata_lines: list[int] = field(default_factory=list)


def _make_item(
    item_id: str, title: str, fields: dict[str, str], source: Source, sections: tuple[str, ...] = ()
) -> Item | None:
    """Build an Item from a parsed heading or front matter, or None for a non-ID."""
    kind = kind_of(item_id)
    if kind is None:
        return None
    revision_text = fields.get("rev", "1")
    return Item(
        id=item_id,
        kind=kind,
        title=title,
        status=fields.get("status") or DEFAULT_STATUS.get(kind, "active"),
        source=source,
        rev=int(revision_text) if revision_text.isdigit() else 1,
        parent_id=parent_id_of(item_id),
        fields=fields,
        sections=sections,
    )


def _metadata_after_heading(
    lines: list[str], heading_index: int, prose: dict[int, str]
) -> tuple[dict[str, str], dict[str, int], set[int]]:
    """Read the status line or field bullets that follow a defining heading.

    Args:
        lines: The file's lines.
        heading_index: 0-based index of the defining heading.
        prose: Line number to prose text, so code and comments are ignored.

    Returns:
        The fields, the line of each key, and the 0-based indexes of the lines
        consumed, so the caller does not count metadata as prose mentions.

    implements: REQ-PARSE-002@3
    """
    fields: dict[str, str] = {}
    key_lines: dict[str, int] = {}
    consumed: set[int] = set()
    index = heading_index + 1
    while index < len(lines) and not lines[index].strip():
        index += 1
    # WHY prose only: a status line inside a code block or comment is an example (REQ-PARSE-007).
    if index >= len(lines) or index + 1 not in prose:
        return fields, key_lines, consumed
    # WHY must start with a backtick: scenario bullets such as
    # "- GIVEN front matter `id: DES-X`" contain backticked pairs too.
    pairs = list(_STATUS_PAIR.finditer(lines[index])) if lines[index].lstrip().startswith("`") else []
    if pairs:
        for pair in pairs:
            fields[pair.group("key")] = pair.group("value").strip()
            key_lines[pair.group("key")] = index + 1
        consumed.add(index)
        return fields, key_lines, consumed
    while index < len(lines) and index + 1 in prose:
        bullet = _FIELD_BULLET.match(lines[index])
        if not bullet:
            break
        fields[bullet.group("key")] = _strip_comment(bullet.group("value"))
        key_lines[bullet.group("key")] = index + 1
        consumed.add(index)
        index += 1
    return fields, key_lines, consumed


def _first_title(structure: MarkdownStructure) -> str:
    """Return the text of the first level-1 heading, or an empty string."""
    return next((heading.text for heading in structure.headings if heading.level == 1), "")


def _section_titles(structure: MarkdownStructure) -> tuple[str, ...]:
    """Titles of the level-2 headings, which name a decision's sections (REQ-CHECK-007).

    Args:
        structure: The parsed Markdown structure.

    Returns:
        The level-2 heading texts in file order.

    >>> _section_titles(read_markdown("# T\\n## Decision\\n```\\n## Not this\\n```\\n## Confirmation\\n"))
    ('Decision', 'Confirmation')
    """
    return tuple(heading.text for heading in structure.headings if heading.level == 2)


def parse_markdown(path: str, text: str) -> ParsedFile:
    """Parse one spec Markdown file into items, links and markers.

    Args:
        path: Repo-relative path, used in sources.
        text: The file contents.

    Returns:
        Everything the file defines or mentions. Nothing is judged here.

    implements: REQ-LOOP-002@1, REQ-PARSE-001@3, REQ-PARSE-002@3, REQ-PARSE-003@1, REQ-PARSE-007@2

    >>> parsed = parse_markdown("s.md", "## REQ-A-001: Thing\\n`rev: 2`\\n\\n#### REQ-A-001.1: Case\\nSee ADR-0001.\\n")
    >>> [(item.id, item.rev, item.parent_id) for item in parsed.items]
    [('REQ-A-001', 2, None), ('REQ-A-001.1', 1, 'REQ-A-001')]
    >>> [(link.relation, link.target_id, link.source_id) for link in parsed.links]
    [('mentions', 'ADR-0001', 'REQ-A-001.1')]
    """
    parsed = ParsedFile()
    front_matter = parse_front_matter(text)
    structure = read_markdown(text)
    lines = text.splitlines()
    file_item_id: str | None = None

    declared_id = front_matter.fields.get("id")
    if isinstance(declared_id, str) and kind_of(declared_id) in FILE_KINDS:
        scalar_fields = {key: value for key, value in front_matter.fields.items() if isinstance(value, str)}
        title = _first_title(structure) or scalar_fields.get("title", "")
        sections = _section_titles(structure)
        file_item = _make_item(
            declared_id, title, scalar_fields, Source(path, front_matter.key_lines.get("id", 1)), sections
        )
        if file_item is not None:
            parsed.items.append(file_item)
            file_item_id = file_item.id
    for key in LINK_KEYS:
        for target_id, pinned_rev in _link_targets(_as_list(front_matter.fields.get(key))):
            parsed.links.append(
                Link(key, target_id, Source(path, front_matter.key_lines.get(key, 1)), file_item_id, pinned_rev)
            )

    headings_by_line = {heading.line: heading for heading in structure.headings}
    skip_lines: set[int] = set()  # 1-based lines already read as metadata
    current_item_id = file_item_id
    for line_number, prose in structure.prose.items():
        if line_number in skip_lines:
            continue
        heading = headings_by_line.get(line_number)
        defining = _DEFINING_HEADING.match(heading.text) if heading and heading.level >= 2 else None
        if defining and kind_of(defining.group("id")) is not None:
            fields, key_lines, consumed = _metadata_after_heading(lines, line_number - 1, structure.prose)
            skip_lines |= {index + 1 for index in consumed}
            parsed.metadata_lines.extend(sorted(index + 1 for index in consumed))
            item = _make_item(defining.group("id"), defining.group("title"), fields, Source(path, line_number))
            if item is not None:
                parsed.items.append(item)
                current_item_id = item.id
                for key in LINK_KEYS:
                    for target_id, pinned_rev in _link_targets(_as_list(fields.get(key))):
                        link_source = Source(path, key_lines.get(key, line_number))
                        parsed.links.append(Link(key, target_id, link_source, item.id, pinned_rev))
            continue
        if heading and heading.level <= 2 and current_item_id != file_item_id:
            # WHY: a new top-level section ends the current item, so prose that
            # follows is not attributed to the previous requirement.
            current_item_id = file_item_id
        for marker in _CLARIFICATION.finditer(prose):
            parsed.markers.append(
                Marker("needs-clarification", marker.group("text").strip(), Source(path, line_number), current_item_id)
            )
        for target_id, pinned_rev in find_ids(prose):
            if target_id != current_item_id:
                parsed.links.append(Link(MENTIONS, target_id, Source(path, line_number), current_item_id, pinned_rev))
    return parsed


# =============================================================================
# Code and tests
# =============================================================================


def parse_source(path: str, text: str, tag: re.Pattern[str] = CODE_TAG) -> list[Link]:
    """Find ID tags in a file: ``implements:`` and ``verifies:`` by default.

    Args:
        path: Repo-relative path, used in sources.
        text: The file contents.
        tag: The tags to read; ``DOC_TAG`` reads ``documents:`` in user docs.

    Returns:
        One Link per ID named in a tag.

    implements: REQ-PARSE-004@1, REQ-PARSE-010@1

    >>> tag_line = "# veri" + "fies: REQ-A-001.2@3, TP-0001.1"  # split so this file is not tagged
    >>> [(l.relation, l.target_id, l.pinned_rev) for l in parse_source("t.py", tag_line)]
    [('verifies', 'REQ-A-001.2', 3), ('verifies', 'TP-0001.1', None)]
    """
    links: list[Link] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        found = tag.search(line)
        if not found:
            continue
        for target_id, pinned_rev in find_ids(found.group("rest")):
            links.append(Link(found.group("relation"), target_id, Source(path, line_number), None, pinned_rev))
    return links


def find_wrapped_tags(path: str, text: str) -> list[Source]:
    """Find lines right after a tag that hold nothing but IDs.

    Such a line is a tag wrapped by hand; ``parse_source`` reads only the tag's own
    line, so its IDs would be lost without a word.

    Args:
        path: Repo-relative path, used in sources.
        text: The file contents.

    Returns:
        The source of each wrapped line.

    implements: REQ-CHECK-012@1

    >>> tag = "implements" + ":"  # split so this file is not tagged
    >>> find_wrapped_tags("a.py", f"{tag} REQ-A-001@1,\\nREQ-A-002@1\\n")
    [Source(path='a.py', line=2)]
    >>> find_wrapped_tags("a.py", f"{tag} REQ-A-001@1\\nStores tasks (see REQ-A-002).\\n")
    []
    """
    lines = text.splitlines()
    wrapped: list[Source] = []
    for index in range(1, len(lines)):
        if not CODE_TAG.search(lines[index - 1]):
            continue
        # WHY strip comment marks and commas: what is left must be empty for the
        # line to hold only IDs; any prose means it is not a wrapped tag.
        leftover = ID_PATTERN.sub("", lines[index]).replace(",", "").strip(" \t#/*;-")
        if not leftover and ID_PATTERN.search(lines[index]):
            wrapped.append(Source(path, index + 1))
    return wrapped


def find_long_tags(path: str, text: str, limit: int) -> list[Source]:
    """Find tag lines longer than ``limit`` that could be split.

    A line with one ID cannot get shorter by repeating the tag, so it is skipped.

    Args:
        path: Repo-relative path, used in sources.
        text: The file contents.
        limit: The longest allowed tag line, in characters.

    Returns:
        The source of each tag line over the limit that names more than one ID.

    implements: REQ-CHECK-013@1

    >>> tag = "implements" + ":"  # split so this file is not tagged
    >>> find_long_tags("a.py", f"{tag} REQ-A-001@1, REQ-A-002@1\\n", 30)
    [Source(path='a.py', line=1)]
    >>> find_long_tags("a.py", f"{tag} REQ-A-001@1\\n", 10)
    []
    """
    long_lines: list[Source] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        tag = CODE_TAG.search(line)
        if tag and len(line) > limit and len(list(find_ids(tag.group("rest")))) > 1:
            long_lines.append(Source(path, line_number))
    return long_lines


# =============================================================================
# ID order in tags and front matter link lists (REQ-CHECK-016)
# =============================================================================

# WHY only these characters: a tag line with prose after its IDs is the writer's
# note, and reordering it could change its meaning (REQ-CHANGE-009.6).
_PURE_TAG_REST = re.compile(r"(?P<ids>[\sA-Za-z0-9_.@,-]*?)(?P<suffix>\s*(?:-->)?\s*)")
_INLINE_LIST = re.compile(r"^(?P<key>[a-z][a-z-]*):(?P<before>\s*\[)(?P<inner>[^\]]*)\](?P<suffix>.*)$")
_BLOCK_ITEM = re.compile(r"^\s+-\s+(?P<value>[^\s#]+)\s*(?:#.*)?$")


@dataclass(frozen=True)
class TagLine:
    """One tag line that holds only IDs, split so it can be judged and rewritten.

    Attributes:
        line: 1-based line number.
        head: Everything up to and including ``<tag>:``, such as ``    implements:``.
        references: The IDs as written, with their pins.
        suffix: What follows the IDs, such as `` -->``.
    """

    line: int
    head: str
    references: tuple[str, ...]
    suffix: str


@dataclass(frozen=True)
class LinkList:
    """A run of references that must be in ID order: a tag block or a front matter list.

    Attributes:
        lines: The tag lines of a block; empty for a front matter list.
        first_line: 1-based line of the block or the list's key.
        references: Every reference, in written order.
    """

    lines: tuple[TagLine, ...]
    first_line: int
    references: tuple[str, ...]


def sorted_references(references: Iterable[str]) -> list[str]:
    """Return the references in ID order with exact repeats removed.

    implements: REQ-CHECK-016@1

    >>> sorted_references(["REQ-A-010@1", "DES-X", "REQ-A-002@1", "DES-X"])
    ['REQ-A-002@1', 'REQ-A-010@1', 'DES-X']
    """
    return sorted(set(references), key=id_sort_key)


def _tag_line(line_number: int, line: str, tag: re.Pattern[str]) -> TagLine | None:
    """Split a tag line into head, IDs and suffix, or None when it holds anything else."""
    found = tag.search(line)
    if not found:
        return None
    rest = _PURE_TAG_REST.fullmatch(found.group("rest"))
    if rest is None:
        return None
    references = tuple(reference.strip() for reference in rest.group("ids").split(",") if reference.strip())
    if not references or any(not ID_PATTERN.fullmatch(reference) for reference in references):
        return None
    return TagLine(line_number, line[: found.start("rest")], references, rest.group("suffix"))


def tag_blocks(text: str, tag: re.Pattern[str]) -> list[LinkList]:
    """Group consecutive tag lines with the same head and suffix into blocks.

    Args:
        text: The file contents.
        tag: ``CODE_TAG`` or ``DOC_TAG``.

    Returns:
        One LinkList per block, in file order.

    implements: REQ-CHECK-016@1

    >>> tag = "implements" + ":"  # split so this file is not tagged
    >>> [block.references for block in tag_blocks(f"{tag} REQ-A-001@1\\n{tag} DES-X\\nx = 1\\n", CODE_TAG)]
    [('REQ-A-001@1', 'DES-X')]
    """
    blocks: list[list[TagLine]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        current = _tag_line(line_number, line, tag)
        if current is None:
            continue
        previous = blocks[-1][-1] if blocks else None
        if (
            previous
            and previous.line == line_number - 1
            and (previous.head, previous.suffix)
            == (
                current.head,
                current.suffix,
            )
        ):
            blocks[-1].append(current)
        else:
            blocks.append([current])
    return [
        LinkList(tuple(lines), lines[0].line, tuple(ref for tag_line in lines for ref in tag_line.references))
        for lines in blocks
    ]


def front_matter_lists(text: str) -> list[LinkList]:
    """Find the link lists in a file's front matter, inline (``[a, b]``) or as ``- a`` items.

    Only lists whose values are all IDs are returned; ``none`` or prose is left alone.

    Args:
        text: The whole file.

    Returns:
        One LinkList per link key, with the key's line.

    implements: REQ-CHECK-016@1

    >>> [lst.references for lst in front_matter_lists("---\\nsatisfies: [REQ-A-002@1, REQ-A-001@1]\\n---\\n")]
    [('REQ-A-002@1', 'REQ-A-001@1')]
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    found: list[LinkList] = []
    index = 1
    while index < len(lines) and lines[index].strip() != "---":
        line = lines[index]
        inline = _INLINE_LIST.match(line)
        key = line.split(":", 1)[0]
        if inline and inline.group("key") in LINK_KEYS:
            values = tuple(part.strip() for part in inline.group("inner").split(",") if part.strip())
            found.append(LinkList((), index + 1, values))
        elif key in LINK_KEYS and not line[len(key) + 1 :].strip():
            items = []
            while index + 1 < len(lines) and (item := _BLOCK_ITEM.match(lines[index + 1])):
                items.append(item.group("value"))
                index += 1
            found.append(LinkList((), index + 1 - len(items), tuple(items)))
        index += 1
    return [lst for lst in found if lst.references and all(ID_PATTERN.fullmatch(ref) for ref in lst.references)]


@dataclass(frozen=True)
class MetadataValue:
    """A link value on a status line or field bullet: where its IDs sit in the line.

    Attributes:
        line: 1-based line number.
        start: Index in the line where the value starts.
        end: Index in the line where the value ends, before any comment.
        references: The IDs as written.
    """

    line: int
    start: int
    end: int
    references: tuple[str, ...]


def _link_value(line_number: int, line: str, start: int, end: int) -> MetadataValue | None:
    """Return the value between ``start`` and ``end`` when it is a list of IDs only."""
    value = line[start:end]
    core = value.rstrip()
    references = tuple(part.strip() for part in core.split(",") if part.strip())
    if not references or any(not ID_PATTERN.fullmatch(reference) for reference in references):
        return None
    leading = len(core) - len(core.lstrip())
    return MetadataValue(line_number, start + leading, start + len(core), references)


def metadata_values(text: str) -> list[MetadataValue]:
    """Find link values on the status lines and field bullets of a spec file.

    Only lines the parser reads as metadata count, so a backticked example in
    prose or a code block is never touched (REQ-PARSE-007).

    Args:
        text: The whole spec file.

    Returns:
        One MetadataValue per link key whose value holds only IDs.

    implements: REQ-CHECK-016@1

    >>> [v.references for v in metadata_values("### CONV-A-001: X\\n`status: active` · `from: ADR-0012, ADR-0002`\\n")]
    [('ADR-0012', 'ADR-0002')]
    """
    lines = text.splitlines()
    values: list[MetadataValue] = []
    for line_number in parse_markdown("", text).metadata_lines:
        line = lines[line_number - 1]
        pairs = [(m.group("key"), m.start("value"), m.end("value")) for m in _STATUS_PAIR.finditer(line)]
        bullet = None if pairs else _FIELD_BULLET.match(line)
        if bullet:
            core = _strip_comment(bullet.group("value"))
            pairs = [(bullet.group("key"), bullet.start("value"), bullet.start("value") + len(core))]
        for key, start, end in pairs:
            found = _link_value(line_number, line, start, end) if key in LINK_KEYS else None
            if found is not None:
                values.append(found)
    return values


def is_unsorted(link_list: LinkList) -> bool:
    """True when a list is out of ID order, repeats a reference, or mixes kinds on a line of a multi-line tag.

    implements: REQ-CHECK-016@1
    """
    if list(link_list.references) != sorted_references(link_list.references):
        return True
    return len(link_list.lines) > 1 and any(
        len({kind_prefix(ref) for ref in tag_line.references}) > 1 for tag_line in link_list.lines
    )


def find_unsorted_ids(path: str, text: str, tag: re.Pattern[str] | None) -> list[Source]:
    """Find tag blocks (or, with ``tag`` None, a spec file's link lists) that are not in ID order.

    Args:
        path: Repo-relative path, used in sources.
        text: The file contents.
        tag: ``CODE_TAG`` or ``DOC_TAG`` for tags; None for a spec file's front matter,
            status lines and field bullets.

    Returns:
        The first line of each unsorted block or list.

    implements: REQ-CHECK-016@1
    """
    if tag is not None:
        lists = tag_blocks(text, tag)
    else:
        lists = front_matter_lists(text) + [
            LinkList((), value.line, value.references) for value in metadata_values(text)
        ]
    return [Source(path, link_list.first_line) for link_list in lists if is_unsorted(link_list)]


# =============================================================================
# Whole repository
# =============================================================================


def _glob_files(root: Path, patterns: tuple[str, ...]) -> list[str]:
    """Return sorted repo-relative files matching the globs, skipping the index folder."""
    found: set[str] = set()
    for pattern in patterns:
        for file_path in root.glob(pattern):
            if file_path.is_file() and ".speck" not in file_path.parts:
                found.add(file_path.relative_to(root).as_posix())
    return sorted(found)


def _read(path: Path) -> str:
    """Read a file as UTF-8, replacing bytes that do not decode."""
    return path.read_text(encoding="utf-8", errors="replace")


def build_repo(root: Path, config: Config) -> Repo:
    """Parse the spec folder, code and tests under ``root`` into one Repo.

    Args:
        root: The repository root.
        config: Where to find the spec, code and tests.

    Returns:
        The parsed Repo.

    implements: REQ-CHECK-012@1, REQ-CHECK-013@1, REQ-CHECK-016@1, REQ-PARSE-001@3, REQ-PARSE-004@1, REQ-PARSE-010@1
    """
    repo = Repo()
    spec_root = root / config.spec_dir
    spec_files = sorted(spec_root.rglob("*.md")) if spec_root.is_dir() else []
    for spec_file in spec_files:
        relative_path = spec_file.relative_to(root).as_posix()
        repo.spec_files.append(relative_path)
        spec_text = _read(spec_file)
        parsed = parse_markdown(relative_path, spec_text)
        repo.unsorted_ids.extend(find_unsorted_ids(relative_path, spec_text, None))
        for item in parsed.items:
            repo.add_item(item)
        repo.links.extend(parsed.links)
        repo.markers.extend(parsed.markers)
    repo.test_files = _glob_files(root, config.test_globs)
    test_file_set = set(repo.test_files)
    repo.code_files = [path for path in _glob_files(root, config.code_globs) if path not in test_file_set]
    for source_path in repo.code_files + repo.test_files:
        text = _read(root / source_path)
        repo.links.extend(parse_source(source_path, text))
        repo.wrapped_tags.extend(find_wrapped_tags(source_path, text))
        repo.unsorted_ids.extend(find_unsorted_ids(source_path, text, CODE_TAG))
        if config.tag_line_length is not None:
            repo.long_tags.extend(find_long_tags(source_path, text, config.tag_line_length))
    # WHY skip the spec and source files: a repo may keep its spec under docs/, and
    # those files are already read as spec, not as user docs (REQ-PARSE-010).
    taken = {*repo.code_files, *repo.test_files}
    spec_prefix = f"{config.spec_dir.rstrip('/')}/"
    repo.doc_files = [
        path for path in _glob_files(root, config.doc_globs) if path not in taken and not path.startswith(spec_prefix)
    ]
    for doc_path in repo.doc_files:
        doc_text = _read(root / doc_path)
        repo.links.extend(parse_source(doc_path, doc_text, DOC_TAG))
        repo.unsorted_ids.extend(find_unsorted_ids(doc_path, doc_text, DOC_TAG))
    return repo
