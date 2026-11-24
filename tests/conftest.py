"""Shared fixtures: build small throwaway repos on disk.

implements: DES-cli
"""

from __future__ import annotations

import textwrap
from collections.abc import Callable
from pathlib import Path

import pytest

from speck.config import load_config
from speck.model import Repo
from speck.parse import build_repo

MakeRepo = Callable[[dict[str, str]], Path]


@pytest.fixture
def make_repo(tmp_path: Path) -> MakeRepo:
    """Write ``{relative_path: text}`` under a temp root and return the root."""

    def write(files: dict[str, str]) -> Path:
        for relative_path, text in files.items():
            target = tmp_path / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(textwrap.dedent(text).lstrip("\n"), encoding="utf-8")
        return tmp_path

    return write


def load(root: Path) -> Repo:
    """Parse the repo at ``root`` with its own ``speck.toml``."""
    return build_repo(root, load_config(root))


# A small, valid capability used by many tests. Tags are assembled with "+" in
# tests that write them, so this test suite does not tag itself by accident.
TASK_SPEC = """
---
capability: TASK
---
# Tasks

## Requirements

### REQ-TASK-001: Add task
`status: active` · `rev: 1`

The system SHALL store a task with a title.

#### REQ-TASK-001.1: Title stored
- GIVEN no tasks
- WHEN the user adds "milk"
- THEN one task "milk" exists

### REQ-TASK-007: Recurring tasks
`status: active` · `rev: 4`

WHEN a recurring task is completed, the system SHALL create the next one.

#### REQ-TASK-007.1: Daily
- GIVEN a daily task
- WHEN it is completed
- THEN the next one is due tomorrow

#### REQ-TASK-007.2: Weekdays only
- GIVEN a weekday task due Friday
- WHEN it is completed
- THEN the next one is due Monday
"""

STORE_DESIGN = """
---
id: DES-store
status: active
satisfies: [REQ-TASK-001@1, REQ-TASK-007@4]
---
# Task store
"""

VERIFIES = "veri" + "fies"
IMPLEMENTS = "imple" + "ments"
