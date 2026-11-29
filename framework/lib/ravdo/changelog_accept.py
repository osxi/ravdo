"""`ravdo changelog accept <version>`: record a reviewed correction of a released section (RV-228).

The `changelog` check refuses a line that a release tag does not have. This command pins the
section as it stands by its hash in .ravdo-changelog.json, which the project commits; the check
passes the section while it matches, and compares it with the tag again after any other change.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from . import changelog_check, gitattributes
from .config import Config

USAGE = "usage: ravdo changelog accept <version>"


class Refused(Exception):
    pass


def main(cfg: Config, args: list[str]) -> int:
    if "--help" in args or "-h" in args:
        print(USAGE)
        print("\nRecord a reviewed correction of a released [project] changelog section, so that")
        print(f"check passes it while it stays as it is. Commit {changelog_check.RECORD}.")
        return 0
    if len(args) != 2 or args[0] != "accept":
        print(USAGE, file=sys.stderr)
        return 2
    changelog = cfg.get("project", "changelog", default=gitattributes.DEFAULT)
    name = gitattributes.normalize(changelog)
    try:
        if name is None:
            raise Refused(f"[project] changelog {changelog!r} names no file in the project")
        accept(cfg.root, name, args[1].removeprefix("v"))
    except Refused as err:
        print(f"changelog accept: {err}; nothing written", file=sys.stderr)
        return 1
    return 0


def accept(root: Path, name: str, version: str) -> None:
    """Show how the `version` section of root/name differs from its tag and record its hash."""
    file = root / name
    try:
        text = file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as err:
        raise Refused(f"cannot read {name} ({type(err).__name__})") from None
    # Bad headings can move a section's end, so the lines under review would not be the section.
    headings = changelog_check.problems(text)
    if headings:
        found = "; ".join(f"{name}:{n}: {message}" for n, message in headings)
        raise Refused(f"fix the headings first ({found})")
    body = changelog_check.releases(text).get(version)
    if body is None:
        raise Refused(f"no '## {version}' section in {name}")
    baseline = changelog_check.tagged_section(file.resolve(), version)
    if baseline is None:
        raise Refused(
            f"no tag v{version} or {version} holds '## {version}', so check does not compare it"
        )
    tag, released = baseline
    added = changelog_check.new_lines(body, released)
    if not added:
        raise Refused(f"'## {version}' has no line that tag {tag} lacks: nothing to accept")
    record = root / changelog_check.RECORD
    if record.is_symlink() or (record.exists() and not record.is_file()):
        raise Refused(f"{changelog_check.RECORD} is not a regular file")
    try:
        data = changelog_check.records(root)
    except ValueError as err:
        raise Refused(f"cannot use {changelog_check.RECORD} ({err}); fix or restore it") from None
    digest = changelog_check.section_hash(body)
    if data.get(name, {}).get(version) == digest:
        print(f"changelog accept: '## {version}' in {name} is already accepted")
        return
    print(f"changelog accept: '## {version}' in {name} differs from tag {tag}:")
    for line in (Counter(released) - Counter(line for _, line in body)).elements():
        print(f"  removed  {line}")
    for n, line in added:
        print(f"  added    {line}  (line {n})")
    data.setdefault(name, {})[version] = digest
    content = json.dumps(data, sort_keys=True, indent=2) + "\n"
    try:
        record.write_bytes(content.encode("utf-8"))  # no newline translation
    except OSError as err:
        raise Refused(f"cannot write {changelog_check.RECORD} ({type(err).__name__})") from None
    print(
        f"changelog accept: recorded the section's hash in {changelog_check.RECORD}; "
        "commit it with the changelog"
    )
