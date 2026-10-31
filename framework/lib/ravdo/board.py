"""Ready list from the Backlog.md board: To Do tasks whose dependencies are all Done.

Reads backlog/tasks/*.md frontmatter directly (no npx needed). Usage: ravdo ready [--lane X].
Exits 1 on a duplicate roadmap id (archived tasks included), an open task without criteria, or a
task without a milestone that exists in backlog/milestones/.
"""

import re
import sys
from pathlib import Path

PRIO = {"high": 0, "medium": 1, "low": 2}


def load(root: Path, *, include_drafts: bool = False) -> dict[str, dict]:
    tasks = {}
    archive = root / "backlog/archive/tasks"
    for path in (
        list((root / "backlog/tasks").glob("*.md"))
        + list((root / "backlog/completed").glob("*.md"))
        + list(archive.glob("*.md"))
        + (list((root / "backlog/drafts").glob("*.md")) if include_drafts else [])
    ):
        text = path.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            continue
        meta: dict = {"labels": [], "dependencies": [], "path": path}
        key = None
        for line in m.group(1).splitlines():
            if line.startswith("  - ") and key in ("labels", "dependencies"):
                meta[key].append(line[4:].strip().strip("'\""))
                continue
            if line.startswith("  ") and meta.get(key) in (">-", "|-", ">", "|"):
                meta[key] = line.strip()  # folded scalar: first line is enough for display
                continue
            if line.startswith("  ") and key == "title":
                meta[key] += " " + line.strip()
                continue
            k, _, v = line.partition(":")
            key = k.strip()
            v = v.strip()
            if v and key not in ("labels", "dependencies"):
                meta[key] = v[1:-1].replace("''", "'") if v[:1] == v[-1:] == "'" else v.strip('"')
            elif v.startswith("[") and v != "[]":
                meta[key] = [x.strip().strip("'\"") for x in v.strip("[]").split(",")]
        meta["archived"] = path.parent == archive  # counts only toward roadmap id uniqueness
        meta["criteria"] = bool(re.search(r"<!-- AC:BEGIN -->\n- \[[ x]\] #\d", text[m.end() :]))
        if "id" in meta:
            tasks[meta["id"].upper()] = meta
    return tasks


DECISION = "needs-decision"  # waits on the human; listed apart from ready work
DEBT = "review-debt"  # default label: Done, but something only a human can judge is unchecked
GATE_DEBT = 3  # default: this many debts make a human gate due


def decisions(tasks: dict[str, dict]) -> list[dict]:
    return _by_id(
        t for t in tasks.values() if t.get("status") != "Done" and DECISION in t["labels"]
    )


def debt(tasks: dict[str, dict], label: str = DEBT) -> list[dict]:
    return _by_id(t for t in tasks.values() if t.get("status") == "Done" and label in t["labels"])


def gate_due(tasks: dict[str, dict], label: str = DEBT, threshold: int = GATE_DEBT) -> bool:
    return len(debt(tasks, label)) >= threshold


def _by_id(ts) -> list[dict]:
    return sorted(ts, key=lambda t: int(t["id"].split("-")[1]))


def roadmap_id(title: str) -> str | None:
    m = re.match(r"\[([A-Z]+-\d+)\]", title)
    return m.group(1) if m else None


def duplicate_roadmap_ids(tasks: dict[str, dict]) -> dict[str, list[str]]:
    """Roadmap id -> task ids sharing it, over every task (Done and archived included)."""
    by: dict[str, list[str]] = {}
    for t in _by_id(tasks.values()):
        rid = roadmap_id(t.get("title", ""))
        if rid:
            by.setdefault(rid, []).append(t["id"])
    return {k: v for k, v in by.items() if len(v) > 1}


def missing_criteria(tasks: dict[str, dict]) -> list[dict]:
    return _by_id(
        t
        for t in tasks.values()
        if t.get("status") != "Done" and not t.get("archived") and not t.get("criteria", True)
    )


def milestones(root: Path) -> set[str]:
    """Milestone ids (m-N) from backlog/milestones/."""
    out = set()
    for path in (root / "backlog/milestones").glob("*.md"):
        m = re.search(r"^id: (\S+)$", path.read_text(encoding="utf-8"), re.M)
        if m:
            out.add(m.group(1))
    return out


def bad_milestones(tasks: dict[str, dict], known: set[str] | None = None) -> list[dict]:
    """Tasks with no milestone, or (given `known`) one that is not a milestone file."""
    return _by_id(
        t
        for t in tasks.values()
        if not t.get("archived")
        and (not t.get("milestone") or (known is not None and t["milestone"] not in known))
    )


def problems(tasks: dict[str, dict], known_milestones: set[str] | None = None) -> list[str]:
    out = [
        f"roadmap id {rid} is used by {', '.join(ids)}"
        for rid, ids in sorted(duplicate_roadmap_ids(tasks).items())
    ]
    out += [f"{t['id']} is open without acceptance criteria" for t in missing_criteria(tasks)]
    out += [
        f"{t['id']} has no milestone"
        if not t.get("milestone")
        else f"{t['id']} has unknown milestone {t['milestone']}"
        for t in bad_milestones(tasks, known_milestones)
    ]
    return out


def ready(tasks: dict[str, dict], lane: str | None = None) -> list[dict]:
    out = []
    for t in tasks.values():
        if t.get("status") != "To Do" or t.get("archived"):
            continue
        if any(tasks.get(d.upper(), {}).get("status") != "Done" for d in t["dependencies"]):
            continue
        if lane and f"lane-{lane}" not in t["labels"]:
            continue
        if DECISION in t["labels"]:
            continue
        out.append(t)
    return sorted(
        out, key=lambda t: (PRIO.get(t.get("priority", "low"), 3), int(t["id"].split("-")[1]))
    )


def main(argv: list[str], root: Path, label: str = DEBT, threshold: int = GATE_DEBT) -> int:
    lane = argv[argv.index("--lane") + 1] if "--lane" in argv else None
    everything = load(root)
    tasks = {k: t for k, t in everything.items() if not t.get("archived")}
    rows = ready(tasks, lane)
    for t in rows:
        lanes = ",".join(lab[5:] for lab in t["labels"] if lab.startswith("lane-"))
        print(f"{t['id']:>6}  {t.get('priority', '-'):<6} {lanes:<14} {t['title']}")
    progress = [t for t in tasks.values() if t.get("status") == "In Progress"]
    for t in progress:
        print(f"{t['id']:>6}  (in progress) {t['title']}")
    pending_decisions = decisions(tasks)
    for t in pending_decisions:
        print(f"{t['id']:>6}  (needs your decision) {t['title']}")
    if pending_decisions:
        print("possible fork gate (needs-decision): " + ", ".join(t["id"] for t in pending_decisions))
    owed = debt(tasks, label)
    if owed:
        due = "HUMAN GATE DUE" if gate_due(tasks, label, threshold) else f"gate at {threshold}"
        print(f"{label} {len(owed)} ({due}): " + ", ".join(t["id"] for t in owed))
    print(
        f"{len(rows)} ready, {len(progress)} in progress, "
        f"{sum(t.get('status') == 'Done' for t in tasks.values())}/{len(tasks)} done"
    )
    bad = problems(everything, milestones(root))
    for line in bad:
        print(f"board problem: {line}")
    return 1 if bad else 0
