"""Formatter: put IDs in tags and front matter link lists into ID order.

Logic layer. Pure: it turns file text into new file text and plans the writes;
``scaffold.apply_writes`` carries them out (CONV-CODE-004).

implements: REQ-CHANGE-009@1
implements: DES-FORMATTER
"""

from __future__ import annotations

import re
from collections.abc import Callable

from speck.config import Config
from speck.model import Repo, kind_prefix
from speck.parse import (
    CODE_TAG,
    DOC_TAG,
    LinkList,
    front_matter_lists,
    is_unsorted,
    metadata_values,
    sorted_references,
    tag_blocks,
)
from speck.scaffold import UPDATE, PlannedWrite

ReadText = Callable[[str], str]
_BLOCK_ITEM_VALUE = re.compile(r"^\s+-\s+(?P<value>[^\s#]+)")


def _render(head: str, references: list[str], suffix: str) -> str:
    """Write one tag line from its parts."""
    return f"{head} {', '.join(references)}{suffix}"


def _pack(head: str, references: list[str], suffix: str, limit: int | None) -> list[str]:
    """Split references of one kind into lines no longer than ``limit``; one ID may stay long."""
    lines: list[str] = []
    current: list[str] = []
    for reference in references:
        if current and limit is not None and len(_render(head, [*current, reference], suffix)) > limit:
            lines.append(_render(head, current, suffix))
            current = []
        current.append(reference)
    lines.append(_render(head, current, suffix))
    return lines


def format_block(block: LinkList, limit: int | None) -> list[str]:
    """Return the new lines of a tag block: sorted, and one kind per line when it needs several lines.

    Args:
        block: A tag block from ``parse.tag_blocks``.
        limit: ``tag_line_length``, or None for no limit.

    Returns:
        The block's lines, without line endings.

    implements: REQ-CHANGE-009@1

    >>> from speck.parse import tag_blocks, CODE_TAG
    >>> tag = "implements" + ":"  # split so this file is not tagged
    >>> lines = format_block(tag_blocks(f"{tag} REQ-A-002@1, DES-X, REQ-A-001@1", CODE_TAG)[0], None)
    >>> [line.removeprefix(tag) for line in lines]
    [' REQ-A-001@1, REQ-A-002@1, DES-X']
    >>> lines = format_block(tag_blocks(f"{tag} REQ-A-001@1, DES-X\\n{tag} ADR-0001", CODE_TAG)[0], None)
    >>> [line.removeprefix(tag) for line in lines]
    [' REQ-A-001@1', ' DES-X', ' ADR-0001']
    """
    first = block.lines[0]
    references = sorted_references(block.references)
    one_line = _render(first.head, references, first.suffix)
    # WHY keep one line: a short mixed tag reads fine; only a tag that already needs
    # several lines, or no longer fits, is split by kind (REQ-CHANGE-009).
    if len(block.lines) == 1 and (limit is None or len(one_line) <= limit or len(references) == 1):
        return [one_line]
    lines: list[str] = []
    for kind in dict.fromkeys(kind_prefix(reference) for reference in references):
        same_kind = [reference for reference in references if kind_prefix(reference) == kind]
        lines.extend(_pack(first.head, same_kind, first.suffix, limit))
    return lines


def _needs_format(block: LinkList, old_lines: list[str], limit: int | None) -> bool:
    """True when the block is unsorted, or a line of several IDs is past the limit (REQ-CHECK-013)."""
    if is_unsorted(block):
        return True
    return limit is not None and any(
        len(line) > limit and len(tag_line.references) > 1
        for line, tag_line in zip(old_lines, block.lines, strict=True)
    )


def format_tags(text: str, tag: re.Pattern[str], limit: int | None) -> str:
    """Rewrite every tag block that is unsorted or too long; leave all other text as it is.

    Args:
        text: The file contents.
        tag: ``CODE_TAG`` for code and tests, ``DOC_TAG`` for user docs.
        limit: ``tag_line_length``, or None.

    Returns:
        The new file contents; the same string when nothing changes.

    implements: REQ-CHANGE-009@1
    """
    lines = text.splitlines(keepends=True)
    # WHY from the end: replacing a block can change the line count, so later
    # line numbers must be used before earlier blocks move them.
    for block in reversed(tag_blocks(text, tag)):
        start = block.first_line - 1
        end = start + len(block.lines)
        old = [line.rstrip("\r\n") for line in lines[start:end]]
        if not _needs_format(block, old, limit):
            continue
        ending = lines[end - 1][len(old[-1]) :] or "\n"
        lines[start:end] = [f"{new}{ending}" for new in format_block(block, limit)]
    return "".join(lines)


def format_front_matter(text: str) -> str:
    """Sort every front matter link list in place; comments and other keys stay as they are.

    Args:
        text: The whole file.

    Returns:
        The new file contents; the same string when nothing changes.

    implements: REQ-CHANGE-009@1

    >>> format_front_matter("---\\nsatisfies: [REQ-A-002@1, REQ-A-001@1]  # note\\n---\\n")
    '---\\nsatisfies: [REQ-A-001@1, REQ-A-002@1]  # note\\n---\\n'
    """
    lines = text.splitlines(keepends=True)
    for link_list in front_matter_lists(text):
        if not is_unsorted(link_list):
            continue
        key_index = link_list.first_line - 1
        key_line = lines[key_index]
        if "[" in key_line:
            opening = key_line.index("[") + 1
            closing = key_line.index("]", opening)
            new_inner = ", ".join(sorted_references(link_list.references))
            lines[key_index] = f"{key_line[:opening]}{new_inner}{key_line[closing:]}"
            continue
        item_lines = lines[key_index + 1 : key_index + 1 + len(link_list.references)]
        by_value: dict[str, str] = {}
        for item_line in item_lines:
            found = _BLOCK_ITEM_VALUE.match(item_line)
            if found:
                by_value.setdefault(found.group("value"), item_line)
        ordered = [by_value[value] for value in sorted_references(by_value)]
        lines[key_index + 1 : key_index + 1 + len(item_lines)] = ordered
    return "".join(lines)


def format_metadata(text: str) -> str:
    """Sort the link values of status lines and field bullets, such as `` `from: ADR-0012, ADR-0002` ``.

    Args:
        text: The whole spec file.

    Returns:
        The new file contents; the same string when nothing changes.

    implements: REQ-CHANGE-009@1

    >>> format_metadata("### CONV-A-001: X\\n`status: active` | `from: ADR-0012, ADR-0002`\\n")
    '### CONV-A-001: X\\n`status: active` | `from: ADR-0002, ADR-0012`\\n'
    """
    lines = text.splitlines(keepends=True)
    # WHY from the right: a line may hold several values, and rewriting the last
    # one first keeps the earlier offsets valid.
    for value in sorted(metadata_values(text), key=lambda found: (found.line, -found.start)):
        if not is_unsorted(LinkList((), value.line, value.references)):
            continue
        line = lines[value.line - 1]
        sorted_value = ", ".join(sorted_references(value.references))
        lines[value.line - 1] = f"{line[: value.start]}{sorted_value}{line[value.end :]}"
    return "".join(lines)


def format_spec(text: str) -> str:
    """Sort every link list of a spec file: front matter, status lines and field bullets.

    implements: REQ-CHANGE-009@1
    """
    return format_metadata(format_front_matter(text))


def plan_format(repo: Repo, config: Config, read_text: ReadText) -> list[PlannedWrite]:
    """Plan one UPDATE per code, test, doc or spec file whose IDs need formatting.

    Args:
        repo: The parsed repository; supplies the file lists.
        config: Supplies the spec folder and ``tag_line_length``.
        read_text: Reads a repo-relative file.

    Returns:
        The planned writes, in path order.

    Raises:
        OSError: If a file cannot be read.

    implements: REQ-CHANGE-009@1
    """
    jobs: list[tuple[str, Callable[[str], str]]] = [
        *((path, lambda text: format_tags(text, CODE_TAG, config.tag_line_length)) for path in repo.code_files),
        *((path, lambda text: format_tags(text, CODE_TAG, config.tag_line_length)) for path in repo.test_files),
        *((path, lambda text: format_tags(text, DOC_TAG, config.tag_line_length)) for path in repo.doc_files),
        *((path, format_spec) for path in repo.spec_files),
    ]
    writes: list[PlannedWrite] = []
    for path, formatter in jobs:
        text = read_text(path)
        new_text = formatter(text)
        if new_text != text:
            writes.append(PlannedWrite(path, UPDATE, new_text))
    return sorted(writes, key=lambda write: write.path)
