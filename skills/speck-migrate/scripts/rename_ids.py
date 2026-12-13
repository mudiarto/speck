#!/usr/bin/env python3
"""Rename speck IDs across a repo from an old-to-new list.

The list is a TSV file: one row per ID, `old<TAB>new`, extra columns ignored, and
lines starting with `#` skipped. Only whole IDs are renamed: `DES-store` is not
touched inside `DES-store-old` or `DES-store.R1`, and a pin such as `@2` is kept.
Files are the ones git tracks, unless paths are given.

Dry run by default: prints how many IDs each file would change. `--write` applies.

USAGE
    python3 rename_ids.py MAP.tsv [--root DIR] [--write] [PATH ...]

EXIT CODES
    0  done (or nothing to do)
    2  bad arguments or a bad map row
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

# WHY these lookarounds: an ID must not be part of a longer ID. A following "." is
# fine at the end of a sentence but not when more ID follows (".R1").
_BEFORE = r"(?<![A-Za-z0-9_-])"
_AFTER = r"(?![A-Za-z0-9_-]|\.[A-Za-z0-9])"


def read_map(path: Path) -> dict[str, str]:
    """Read `old<TAB>new` rows; raise ValueError on a row that is not two IDs."""
    mapping: dict[str, str] = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        columns = line.split("\t")
        if len(columns) < 2 or not columns[0] or not columns[1]:
            raise ValueError(f"{path}:{number}: expected old<TAB>new, got {line!r}")
        mapping[columns[0]] = columns[1]
    return mapping


def build_pattern(mapping: dict[str, str]) -> re.Pattern[str]:
    """One regex for all old IDs, longest first so `DES-a.R1` wins over `DES-a`."""
    alternatives = "|".join(re.escape(old) for old in sorted(mapping, key=len, reverse=True))
    return re.compile(f"{_BEFORE}(?:{alternatives}){_AFTER}")


def rename(text: str, mapping: dict[str, str], pattern: re.Pattern[str]) -> tuple[str, int]:
    """Return the text with every old ID replaced, and how many were replaced."""
    return pattern.subn(lambda match: mapping[match.group(0)], text)


def tracked_files(root: Path) -> list[Path]:
    """Files git tracks under root."""
    listing = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True)
    return [root / name for name in listing.stdout.decode().split("\0") if name]


def main(argv: list[str]) -> int:
    """Parse arguments, rename IDs in each file, print a per-file count."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("map", type=Path)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--write", action="store_true", help="apply the changes (default: dry run)")
    args = parser.parse_args(argv)
    try:
        mapping = read_map(args.map)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if not mapping:
        print("nothing to rename")
        return 0
    pattern = build_pattern(mapping)
    total = 0
    for path in args.paths or tracked_files(args.root):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue  # binary, a submodule or a deleted file: no IDs to rename
        new_text, count = rename(text, mapping, pattern)
        if count:
            total += count
            print(f"{count:5d}  {path}")
            if args.write:
                path.write_text(new_text, encoding="utf-8")
    print(f"{'renamed' if args.write else 'would rename'} {total} IDs")
    return 0


def _self_check() -> None:
    """Whole IDs only, longest first, pins kept."""
    mapping = {"DES-store": "DES-STORE", "DES-store.R1": "DES-STORE-001"}
    pattern = build_pattern(mapping)
    text = "DES-store, DES-store.R1@2, DES-store-old, XDES-store, see DES-store."
    expected = "DES-STORE, DES-STORE-001@2, DES-store-old, XDES-store, see DES-STORE."
    assert rename(text, mapping, pattern) == (expected, 3), rename(text, mapping, pattern)


if __name__ == "__main__":
    _self_check()
    sys.exit(main(sys.argv[1:]))
