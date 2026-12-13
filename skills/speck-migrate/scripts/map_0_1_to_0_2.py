#!/usr/bin/env python3
"""Propose new names for every speck format 0.1 ID in a repo (ADR-0019).

Finds design, derived-rule and change IDs in their 0.1 shapes in every file git
tracks, works out each new name, and prints a TSV the agent reviews with the user:

    old<TAB>new<TAB>note

`note` is one of:
    defined      the spec defines this ID; rename it
    not-defined  only mentioned, never defined: an example, a typo or a removed
                 item; ask the user before renaming
    collision    two old IDs would get the same new name; ask the user
    invalid      the new name would start with a digit; ask the user for a name

Nothing is written. Feed the reviewed rows to rename_ids.py.

USAGE
    python3 map_0_1_to_0_2.py [--root DIR] > .speck/migrate/0.1-to-0.2.tsv
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

# The 0.1 shapes, copied from speck's model.py before ADR-0019 (commit cec8b82).
_SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
OLD_ID = re.compile(
    rf"(?<![A-Za-z0-9_-])(?P<id>DES-{_SLUG}\.R\d+|DES-{_SLUG}|CHG-\d{{4}}-\d{{2}}-\d{{2}}-{_SLUG})(?![A-Za-z0-9_])"
)
_DEFINITION = re.compile(r"^(?:id:\s*|#+\s+)(?P<id>[A-Za-z0-9.-]+)", re.MULTILINE)
_NAME = re.compile(r"[A-Z][A-Z0-9_]*\Z")


def name_of(slug: str) -> str:
    """`domain-model` -> `DOMAIN_MODEL`."""
    return slug.upper().replace("-", "_")


def new_id(old: str) -> str:
    """The format 0.2 ID for a 0.1 ID."""
    if old.startswith("CHG-"):
        year, month, day, slug = old[4:].split("-", 3)
        return f"CHG-{name_of(slug)}-{year}{month}{day}"
    design, _, rule = old.partition(".R")
    new_design = f"DES-{name_of(design[4:])}"
    return f"{new_design}-{int(rule):03d}" if rule else new_design


def is_valid(new: str) -> bool:
    """True when the NAME part of the new ID starts with a letter."""
    return bool(_NAME.match(new.split("-")[1]))


def text_files(root: Path) -> dict[str, str]:
    """Every git-tracked file under root that decodes as UTF-8."""
    listing = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True)
    files: dict[str, str] = {}
    for name in filter(None, listing.stdout.decode().split("\0")):
        try:
            files[name] = (root / name).read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue
    return files


def spec_dir(root: Path) -> str:
    """The spec folder from speck.toml, `speck` by default."""
    config = root / "speck.toml"
    if not config.is_file():
        return "speck"
    return tomllib.loads(config.read_text(encoding="utf-8")).get("speck", {}).get("spec_dir", "speck")


def propose(files: dict[str, str], spec_folder: str) -> list[tuple[str, str, str]]:
    """Rows of (old, new, note), sorted by old ID."""
    found = {match.group("id") for text in files.values() for match in OLD_ID.finditer(text)}
    defined = {
        match.group("id")
        for name, text in files.items()
        if name.startswith(f"{spec_folder}/") and name.endswith(".md")
        for match in _DEFINITION.finditer(text)
    }
    news = {old: new_id(old) for old in found}
    counts = Counter(news.values())
    rows = []
    for old in sorted(found):
        new = news[old]
        if not is_valid(new):
            note = "invalid"
        elif counts[new] > 1:
            note = "collision"
        else:
            note = "defined" if old in defined else "not-defined"
        rows.append((old, new, note))
    return rows


def main(argv: list[str]) -> int:
    """Print the proposed map as TSV, with a summary on stderr."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    rows = propose(text_files(args.root), spec_dir(args.root))
    print("# old\tnew\tnote")
    for row in rows:
        print("\t".join(row))
    print(dict(Counter(note for _old, _new, note in rows)), file=sys.stderr)
    return 0


def _self_check() -> None:
    """The three shapes map as ADR-0019 says."""
    assert new_id("DES-domain-model") == "DES-DOMAIN_MODEL"
    assert new_id("DES-store.R2") == "DES-STORE-002"
    assert new_id("CHG-2026-12-10-late-completion") == "CHG-LATE_COMPLETION-20261210"
    assert not is_valid(new_id("DES-2fa"))
    files = {"speck/a.md": "---\nid: DES-a-b\n---\n### DES-a-b.R1: Rule\nsee DES-a_b and DES-x\n"}
    assert propose(files, "speck") == [
        ("DES-a-b", "DES-A_B", "defined"),
        ("DES-a-b.R1", "DES-A_B-001", "defined"),
        ("DES-x", "DES-X", "not-defined"),
    ]


if __name__ == "__main__":
    _self_check()
    sys.exit(main(sys.argv[1:]))
