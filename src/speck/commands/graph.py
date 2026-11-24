"""Print the spec as a graph of nodes and typed edges.

EXAMPLES
    speck-graph --json
    speck-graph

IO CONTRACT
    stdout  one line "N nodes, M edges"; or with --json one JSON object with
            "nodes" and "edges" lists.
    stderr  errors, such as a folder with no speck/ spec.

EXIT CODES
    0  success
    1  no spec in the folder
    2  usage error
"""
# implements: REQ-GRAPH-001@1, DES-cli

from __future__ import annotations

from speck.cli import EXIT_FAILURE, EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.graph import build_graph, graph_to_dict
from speck.progress import requirement_flags, requirement_states

app = make_app("speck-graph", __doc__)


@app.default
def graph_command(*, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Print the graph of every item, code file and test file with its links.

    Args:
        root: Repository root.
        json_output: Print the whole graph as one JSON object.

    Returns:
        The process exit code.

    implements: REQ-GRAPH-001@1
    """
    output = Output("speck-graph", json_output)
    workspace = load_workspace(root)
    if not (workspace.root / workspace.config.spec_dir).is_dir():
        output.error(f"no {workspace.config.spec_dir}/ folder in {workspace.root}")
        return EXIT_FAILURE
    repo = workspace.repo
    document = graph_to_dict(build_graph(repo, requirement_states(repo), requirement_flags(repo)))
    output.result(f"{len(document['nodes'])} nodes, {len(document['edges'])} edges", **document)
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-GRAPH-001@1
    """
    main_for(app)


if __name__ == "__main__":
    main()
