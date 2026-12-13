"""Lower layers never import higher ones.

implements: DES-CLI
"""

from __future__ import annotations

import ast
from pathlib import Path

# verifies: CONV-CODE-001

PACKAGE = Path(__file__).resolve().parent.parent / "src" / "speck"
LAYER_OF = {
    "model": 0,
    "config": 0,
    "parse": 1,
    "rules": 2,
    "queries": 2,
    "progress": 2,
    "graph": 2,
    "pick": 2,
    "loop": 2,
    "scaffold": 2,
    "fmt": 2,
    "cli": 3,
    "commands": 3,
}


def speck_imports(path: Path) -> set[str]:
    """Return the names of the speck modules that the file at ``path`` imports."""
    tree = ast.parse(path.read_text())
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("speck."):
            modules.add(node.module.split(".")[1])
    return modules


def test_imports_point_down_or_sideways() -> None:
    for name, layer in LAYER_OF.items():
        paths = list((PACKAGE / name).glob("*.py")) if name == "commands" else [PACKAGE / f"{name}.py"]
        for path in paths:
            for imported in speck_imports(path) - {name}:
                assert LAYER_OF.get(imported, -1) <= layer, f"{path.name} (layer {layer}) imports {imported}"
