"""Refuse a changelog whose headings a union merge has combined (RV-188).

`ravdo check` runs this as its `changelog` step on [project] changelog, the file that gets the
union rule (RV-211). To guard another file:

    python3 changelog_check.py <changelog>

With `merge=union`, a release that edits the `## Unreleased` line while another branch adds an
entry under it merges without a conflict and keeps both lines. The result has two Unreleased
headings, or a release heading beside the Unreleased one: out of order, or with no blank line
between the sections. All three fail here. A changelog with no Unreleased heading passes when
each `## ` heading has a blank line above it.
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
    return report(Path(argv[0]), argv[0])


def guard(root: Path, changelog) -> int:
    """The `check` step for [project] changelog. A file that does not exist (a new project) and
    a value gitattributes.py writes no rule for both pass, with a line saying why."""
    from . import gitattributes  # here: run as a script, this file has no package

    name = gitattributes.normalize(changelog)
    if name is None:
        print(
            f"changelog check: warning: [project] changelog {changelog!r} is not a file path "
            "inside the project; nothing checked"
        )
        return 0
    if not (root / name).is_file():
        print(f"changelog check: no file at {name}; nothing to check")
        return 0
    return report(root / name, name)


def report(file: Path, path: str) -> int:
    """Print the verdict on `file`, naming it `path`."""
    try:
        text = file.read_text(encoding="utf-8-sig")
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
