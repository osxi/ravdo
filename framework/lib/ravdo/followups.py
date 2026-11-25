"""`ravdo followups <handoff> [--dry-run]`: file a handoff's Follow-ups as board tasks.

Each follow-up is one bullet in the handoff's `## Follow-ups` section:

    - [PRC-040] Title | criterion: One observable result | milestone: m-4 | labels: P3, size-S

`criterion:` may repeat; `labels:` is optional. An item without a roadmap id, a criterion or a
known milestone is reported and nothing is filed (never guessed). The title's roadmap id must
be unused, so a second run refuses instead of filing duplicates.
"""

import re
import sys
from pathlib import Path

from . import board, board_backend, brief
from .taskshape import roadmap_id

KEYS = ("criterion", "milestone", "labels")
BULLET = re.compile(r"^\s*[-*]\s+(.*\S)\s*$")
NONE = re.compile(r"^(none|n/a)\.?$", re.I)


def parse(section: str) -> list[tuple[str, dict]]:
    """(line, task payload or {"problems": [...]}) per bullet, in order."""
    items = []
    for line in section.splitlines():
        found = BULLET.match(line)
        if not found:
            continue
        title, *fields = [part.strip() for part in found.group(1).split(" | ")]
        payload: dict = {"title": title, "criteria": [], "labels": [], "problems": []}
        if roadmap_id(title) is None:
            payload["problems"].append("no roadmap id at the start of the title, e.g. [PRC-040]")
        for field in fields:
            key, _, value = field.partition(":")
            key, value = key.strip().lower(), value.strip()
            if key not in KEYS or not value:
                payload["problems"].append(f"unknown or empty field {field!r}")
            elif key == "criterion":
                payload["criteria"].append(value)
            elif key == "labels":
                payload["labels"] += [x.strip() for x in value.split(",") if x.strip()]
            else:
                payload["milestone"] = value
        if not payload["criteria"]:
            payload["problems"].append("missing criterion")
        if not payload.get("milestone"):
            payload["problems"].append("missing milestone")
        items.append((line.strip(), payload))
    return items


def problems(items: list[tuple[str, dict]], known: set[str], used: set[str]) -> list[str]:
    out, seen = [], set()
    for _, task in items:
        found = list(task["problems"])
        rid = roadmap_id(task["title"])
        if task.get("milestone") and task["milestone"] not in known:
            found.append(f"unknown milestone {task['milestone']} (board has {sorted(known)})")
        if rid and (rid in used or rid in seen):
            found.append(f"roadmap id {rid} is already used")
        seen.add(rid)
        out += [f"{task['title']}: {p}" for p in found]
    return out


def main(argv: list[str], root: Path) -> int:
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) != 1 or set(argv) - {paths[0], "--dry-run"}:
        print("usage: ravdo followups <handoff> [--dry-run]", file=sys.stderr)
        return 2
    try:
        text = Path(paths[0]).read_text(encoding="utf-8")
    except OSError as err:
        print(f"ravdo: cannot read {paths[0]}: {err.strerror}", file=sys.stderr)
        return 1
    section = brief.handoff_section(text, "Follow-ups")
    if section is None:
        print(f"ravdo: {paths[0]} has no non-empty '## Follow-ups' section", file=sys.stderr)
        return 1
    items = parse(section)
    if not items:
        if NONE.match(section.strip()):
            print("followups: none to file")
            return 0
        print(f"ravdo: no follow-up items (bullets) found in {paths[0]}", file=sys.stderr)
        return 1
    tasks = board.load(root, include_drafts=True)
    used = {roadmap_id(t["title"]) for t in tasks.values()}
    found = problems(items, board.milestones(root), used)
    if found:
        for problem in found:
            print(f"ravdo: {problem}", file=sys.stderr)
        print(f"ravdo: nothing filed: {len(found)} problem(s)", file=sys.stderr)
        return 1
    backend = board_backend.for_root(root)
    for _, task in items:
        payload = {k: v for k, v in task.items() if k != "problems"}
        if "--dry-run" in argv:
            print(f"would file {task['title']} ({task['milestone']})")
            continue
        made = backend.call("create", payload=payload)["task"]
        print(f"filed {made['id']}: {made['title']}")
    return 0
