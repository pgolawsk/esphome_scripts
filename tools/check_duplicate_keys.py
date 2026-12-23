#!/usr/bin/env python3
"""Pre-commit hook: report plain duplicate keys in a YAML mapping (BACKLOG #66).

yamllint's `key-duplicates` is off because this repo repeats `<<:` on purpose.
This check covers the rest: any other key repeated in the same mapping, which
the ESPHome loader rejects only at `esphome config` time.
"""
from __future__ import annotations

import sys

import yaml


def duplicates(node: yaml.Node | None, seen: set[int]) -> list[tuple[int, str]]:
    if node is None or id(node) in seen:  # anchors can make cycles
        return []
    seen.add(id(node))
    out: list[tuple[int, str]] = []
    if isinstance(node, yaml.MappingNode):
        keys: set[str] = set()
        for key, value in node.value:
            if isinstance(key, yaml.ScalarNode) and key.value != "<<":
                if key.value in keys:
                    out.append((key.start_mark.line + 1, key.value))
                keys.add(key.value)
            out += duplicates(value, seen)
    elif isinstance(node, yaml.SequenceNode):
        for item in node.value:
            out += duplicates(item, seen)
    return out


def main(argv: list[str]) -> int:
    failed = False
    for path in argv[1:]:
        with open(path, encoding="utf-8") as f:
            try:
                found = duplicates(yaml.compose(f, Loader=yaml.SafeLoader), set())
            except yaml.YAMLError:
                continue  # syntax errors are reported by check-yaml
        for line, key in found:
            print(f"{path}:{line}: duplicate key '{key}'")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
