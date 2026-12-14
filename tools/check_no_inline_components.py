#!/usr/bin/env python3
"""Pre-commit hook: no new inline component definitions in device files.

Rule (AGENTS.md → "Device files: no inline components"): device files in
the stage folders (0_DEV/, 1_UAT/, 2_PROD/; any `N_NAME/`, scoped by the
`files:` pattern in .pre-commit-config.yaml) define no components themselves. Every sensor /
binary_sensor / text_sensor / output / light / switch / button / display
comes in by `!include` from its category folder, with vars. An exception
needs the marker comment `# inline-ok: <reason>` on the `- platform:` line.

Only STAGED ADDED lines are checked (`git diff --cached -U0`), so the inline
blocks that predate the rule (e.g. epaper displays in esp32-05/-35/c3_dev,
miniss_dev) do not block commits that edit around them.
"""
from __future__ import annotations

import re
import subprocess
import sys

RE_HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
RE_PLATFORM = re.compile(r"^\s*- platform:")
MARKER = "# inline-ok:"


def added_lines(path: str) -> list[tuple[int, str]]:
    """Return (new line number, text) for every staged added line of path."""
    diff = subprocess.run(
        ["git", "diff", "--cached", "-U0", "--no-color", "--", path],
        capture_output=True, text=True, check=True,
    ).stdout
    out: list[tuple[int, str]] = []
    lineno = 0
    for raw in diff.splitlines():
        m = RE_HUNK.match(raw)
        if m:
            lineno = int(m.group(1))
            continue
        if raw.startswith("+++"):
            continue
        if raw.startswith("+"):
            out.append((lineno, raw[1:]))
            lineno += 1
    return out


def main(argv: list[str]) -> int:
    errors = 0
    for path in argv:
        for lineno, text in added_lines(path):
            if RE_PLATFORM.match(text) and MARKER not in text:
                print(
                    f"{path}:{lineno}: inline component definition: {text.strip()}\n"
                    f"  fix: move it to an include in its category folder "
                    f"(sensors/, outputs/, lights/, ...) and `- !include` it with vars,\n"
                    f"  or mark a justified exception on this line: `{MARKER} <reason>`"
                )
                errors += 1
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
