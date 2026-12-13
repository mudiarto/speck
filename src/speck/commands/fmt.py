"""Put the IDs in tags and front matter link lists into ID order.

Without --write it lists the files it would change and exits 1 if there are any,
so it can guard a commit or CI. With --write it rewrites them: IDs sorted and
without repeats, a tag on several lines (or past tag_line_length) as one line
per kind. It changes no other character (REQ-CHANGE-009).

EXAMPLES
    speck-fmt              list files to format
    speck-fmt --write      format them

IO CONTRACT
    stdout  one line per file: "would format PATH" or "formatted PATH"
    stderr  errors.

EXIT CODES
    0  nothing to format, or formatted with --write
    1  files need formatting (without --write), or a file could not be read or written
    2  usage error
"""
# implements: REQ-CHANGE-009@1
# implements: DES-CLI

from __future__ import annotations

from typing import Annotated

from cyclopts import Parameter

from speck.cli import EXIT_FAILURE, EXIT_OK, JsonFlag, Output, RootOption, load_workspace, main_for, make_app
from speck.fmt import plan_format
from speck.scaffold import apply_writes

app = make_app("speck-fmt", __doc__)


@app.default
def fmt_command(
    *,
    write: Annotated[bool, Parameter(name="--write", negative="")] = False,
    root: RootOption = ".",
    json_output: JsonFlag = False,
) -> int:
    """List, or with --write rewrite, the files whose IDs are not in ID order.

    Parameters
    ----------
    write
        Rewrite the files instead of listing them.

    Returns:
        0 when nothing is left to format, 1 otherwise.

    implements: REQ-CHANGE-009@1
    """
    output = Output("speck-fmt", json_output)
    workspace = load_workspace(root)
    try:
        writes = plan_format(workspace.repo, workspace.config, workspace.read_text)
        done = apply_writes(workspace.root, writes) if write else writes
    except OSError as os_error:
        output.error(os_error.strerror or str(os_error), path=os_error.filename)
        return EXIT_FAILURE
    action = "formatted" if write else "would format"
    for planned in done:
        output.result(f"{action} {planned.path}", path=planned.path, action=action)
    return EXIT_OK if write or not done else EXIT_FAILURE


def main() -> None:
    """Console-script entry point.

    implements: REQ-CHANGE-009@1
    """
    main_for(app)
