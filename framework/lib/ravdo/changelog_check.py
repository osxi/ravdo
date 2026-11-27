"""Check job: refuse a changelog whose headings a union merge has combined (RV-188).

    python3 changelog_check.py <changelog>

With `merge=union`, a release that edits the `## Unreleased` line while another branch adds an
entry under it merges without a conflict and keeps both lines. The result has two Unreleased
headings, or a release heading beside the Unreleased one: out of order, or with no blank line
between the sections. All three fail here. A changelog with no Unreleased heading passes.
"""

import re
import sys
from pathlib import Path

SECTION = re.compile(r"^##\s")
UNRELEASED = re.compile(r"^##\s+\[?unreleased\b", re.I)


def problems(text: str) -> list[tuple[int, str]]:
    """(line number, message) for every heading problem, in file order."""
    lines = text.splitlines()
    sections = [n for n, line in enumerate(lines, 1) if SECTION.match(line)]
    unreleased = [n for n in sections if UNRELEASED.match(lines[n - 1])]
    out = []
    if len(unreleased) > 1:
        where = ", ".join(map(str, unreleased))
        out.append(
            (unreleased[1], f"{len(unreleased)} '## Unreleased' headings (lines {where}); keep one")
        )
    if unreleased and unreleased[0] != sections[0]:
        out.append((unreleased[0], "'## Unreleased' must be the first '## ' section"))
    for n in sections:
        if n > 1 and lines[n - 2].strip():
            out.append((n, f"no blank line above '{lines[n - 1].strip()}'"))
    return sorted(out)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: changelog_check.py <changelog>")
        return 2
    path = argv[0]
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as err:
        print(f"changelog check: cannot read {path} ({type(err).__name__})")
        return 1
    found = problems(text)
    for n, message in found:
        print(f"changelog check: {path}:{n}: {message}")
    if found:
        print("After fixing the headings, check that each entry is in the right section.")
        return 1
    print("changelog check: headings are ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
