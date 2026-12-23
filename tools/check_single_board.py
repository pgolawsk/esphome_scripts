#!/usr/bin/env python3
"""Pre-commit hook: a device file must not pull in two different
`board_*.yaml` includes, directly or through nested includes (BACKLOG #47).

First-key-wins on `<<:` means the second board's `esphome:` and other shared
blocks are dropped silently, and only the chip blocks (`esp8266:` vs `esp32:`)
clash later.

Checks every device file on each run, because the mistake can also come from
an edited include. Commented-out includes are ignored.
"""
from __future__ import annotations

import sys
from pathlib import Path

from check_includes import RE_SIMPLE, RE_WRAPPED, strip_comment


def boards_of(path: Path, seen: set[Path]) -> set[str]:
    """Names of all board files reachable from `path`."""
    if path in seen or not path.is_file():
        return set()
    seen.add(path)
    found = {path.name} if path.name.startswith("board_") else set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = strip_comment(raw)
        for regex in (RE_SIMPLE, RE_WRAPPED):
            for m in regex.finditer(line):
                found |= boards_of((path.parent / m.group(1)).resolve(), seen)
    return found


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    failed = False
    for device in sorted(root.glob("[0-9]_*/*.y*ml")):
        if device.name == "secrets.yaml":
            continue
        boards = boards_of(device.resolve(), set())
        if len(boards) > 1:
            print(f"{device.relative_to(root)}: includes {len(boards)} board files: {', '.join(sorted(boards))}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
