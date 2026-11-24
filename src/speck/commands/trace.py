"""Show everything connected to one ID.

EXAMPLES
    speck-trace REQ-CHECK-008
    speck-trace DES-rules --json

IO CONTRACT
    stdout  the item, its children, outgoing and incoming links.
    stderr  errors, such as an unknown ID.

EXIT CODES
    0  success
    1  unknown ID
    2  usage error
"""
# implements: REQ-TRACE-001@1, DES-cli

from __future__ import annotations

from speck.cli import EXIT_FAILURE, EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.model import Link
from speck.queries import trace

app = make_app("speck-trace", __doc__)


def _link_fields(link: Link) -> dict[str, object]:
    """Return the JSON form of a link."""
    return {
        "relation": link.relation,
        "target_id": link.target_id,
        "source_id": link.source_id,
        "source": str(link.source),
        "pinned_rev": link.pinned_rev,
    }


def _pin(link: Link) -> str:
    """Return ``@rev`` for a pinned link, else an empty string."""
    return f"@{link.pinned_rev}" if link.pinned_rev is not None else ""


@app.default
def trace_command(item_id: str, /, *, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Show the item, its children and its links in both directions.

    Parameters
    ----------
    item_id
        The ID to trace, for example REQ-CHECK-008.

    implements: REQ-TRACE-001@1
    """
    output = Output("speck-trace", json_output)
    result = trace(load_workspace(root).repo, item_id)
    if result is None:
        output.error(f"no such item: {item_id}", item_id=item_id)
        return EXIT_FAILURE
    item = result.item
    if json_output:
        output.result(
            "",
            id=item.id,
            kind=item.kind.value,
            title=item.title,
            status=item.status,
            rev=item.rev,
            source=str(item.source),
            children=[child.id for child in result.children],
            outgoing=[_link_fields(link) for link in result.outgoing],
            incoming=[_link_fields(link) for link in result.incoming],
        )
        return EXIT_OK
    lines = [
        f"{item.id}: {item.title}",
        f"  {item.kind.value}, {item.status}, rev {item.rev}, defined at {item.source}",
    ]
    if result.children:
        lines.append("children:")
        # WHY the location: a design's derived requirements may live in several files (REQ-DERIVED-009).
        lines += [f"  {child.id}: {child.title}  ({child.source})" for child in result.children]
    if result.outgoing:
        lines.append("links from it:")
        lines += [f"  {link.relation} {link.target_id}{_pin(link)}  ({link.source})" for link in result.outgoing]
    if result.incoming:
        lines.append("links to it:")
        lines += [
            f"  {link.source_id or link.source.path} {link.relation} {link.target_id}{_pin(link)}  ({link.source})"
            for link in result.incoming
        ]
    output.result("\n".join(lines))
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-TRACE-001@1
    """
    main_for(app)
