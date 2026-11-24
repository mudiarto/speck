"""Scaffold the speck layout in a repo: spec folders, starter docs, AGENTS.md, speck.toml.

Existing files are never touched; they are reported as skipped. A file in your
personal template folder ($SPECK_TEMPLATES, else ~/.config/speck/templates)
replaces the built-in template with the same path, for example init/coding.md.

EXAMPLES
    speck-init --dry-run         show what would be created
    speck-init                   create it

IO CONTRACT
    stdout  one line per file: ACTION PATH
    stderr  errors.

EXIT CODES
    0  success
    1  a file could not be written
    2  usage error
"""
# implements: REQ-CHANGE-005@1, REQ-CHANGE-006@1, DES-cli

from __future__ import annotations

from pathlib import Path

from speck.cli import (
    EXIT_FAILURE,
    EXIT_OK,
    DryRunFlag,
    JsonFlag,
    Output,
    RootOption,
    load_run_config,
    main_for,
    make_app,
)
from speck.scaffold import apply_writes, plan_init

app = make_app("speck-init", __doc__)


@app.default
def init_command(*, dry_run: DryRunFlag = False, root: RootOption = ".", json_output: JsonFlag = False) -> int:
    """Create the starter spec layout; existing files are skipped, never changed.

    Args:
        dry_run: Report what would be created, write nothing.
        root: Repository root.
        json_output: Print JSON Lines.

    Returns:
        The process exit code.

    implements: REQ-CHANGE-005@1, REQ-CHANGE-006@1
    """
    output = Output("speck-init", json_output)
    root_path = Path(root).resolve()
    config = load_run_config(root_path)
    if config.template_dir and Path(config.template_dir).is_dir():
        output.note(f"using personal templates from {config.template_dir}")
    writes = plan_init(root_path, config)
    try:
        done = writes if dry_run else apply_writes(root_path, writes)
    except OSError as os_error:
        output.error(os_error.strerror or str(os_error))
        return EXIT_FAILURE
    for write in done:
        action = f"would {write.action}" if dry_run and write.action != "skip" else write.action
        output.result(f"{action:<13} {write.path}", action=write.action, path=write.path, dry_run=dry_run)
    return EXIT_OK


def main() -> None:
    """Console-script entry point.

    implements: REQ-CHANGE-005@1
    """
    main_for(app)
