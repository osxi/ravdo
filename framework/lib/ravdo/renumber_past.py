"""Work that was forked before a renumbering and is merged after it (ADR-0012, point 6).

A renumbering commit names each change, and after it the two commits that gave the old id to an
item: the renumbered item's and the pushed one's.

    Renumbered: RV-2 -> RV-3
    Renumbered-from: RV-2 <commit> <commit>

An unpushed line whose commit was made beside the renumbering, on a worker's branch or here during a
check, follows the change when that commit had the first in view and not the second. With only the
second it means the pushed item, and otherwise it is listed for a person. A renumbering of which it
had neither in view does not count where the id is explained by another one.
"""

import functools
import re
from dataclasses import dataclass
from pathlib import Path

from .id_lines import LABEL, Change, git, label_key, within

UNKNOWN = "-"
CHANGED = re.compile(r"^Renumbered: (\S+) -> (\S+)$", re.M)
FROM = re.compile(r"^Renumbered-from: (\S+) ([0-9a-f]{40,64}|-) ([0-9a-f]{40,64}|-)$", re.M)


@dataclass(frozen=True)
class Renumbering:
    """One id that the commit `by` changed (empty for one that is not committed yet), and the
    commits that gave `old` to the renumbered item (`own`) and to the pushed one."""

    old: str
    new: str
    own: str
    pushed: str
    by: str = ""


def told(renumberings: list[Renumbering]) -> str:
    """The lines of the commit message that `past` reads."""
    changed = "".join(f"Renumbered: {r.old} -> {r.new}\n" for r in renumberings)
    origins = "".join(f"Renumbered-from: {r.old} {r.own} {r.pushed}\n" for r in renumberings)
    return f"{changed}\n{origins}"


def past(root: Path, base: str) -> list[Renumbering]:
    """The renumberings in HEAD that some unpushed work was forked before, oldest first."""
    listed = git(root, "rev-list", "--boundary", f"{base}..HEAD").split()
    forks = [commit[1:] for commit in listed if commit.startswith("-")]
    if not forks:
        return []
    known = git(root, "merge-base", "--octopus", *forks).split()
    chosen = ("--reverse", "--topo-order", "--grep=^Renumbered: ", "HEAD")
    out = []
    for entry in git(
        root, "log", "--format=%H%n%B%x00", *chosen, *(f"^{commit}" for commit in known)
    ).split("\0"):
        by, _, message = entry.strip().partition("\n")
        origins = {old: (own, pushed) for old, own, pushed in FROM.findall(message)}
        for old, new in CHANGED.findall(message):
            if LABEL.fullmatch(old) and LABEL.fullmatch(new):
                own, pushed = origins.get(old, (UNKNOWN, UNKNOWN))
                out.append(Renumbering(old, new, own, pushed, by))
    return out


def newest(change: Renumbering, later: list[Renumbering]) -> str:
    """The id that the item has now. An item renumbered again got its id from the commit before."""
    next_ones = {(r.own, label_key(r.old)): r for r in later}
    while change.by and (follower := next_ones.get((change.by, label_key(change.new)))):
        change = follower
    return change.new


def changes(root: Path, base: str, now: list[Renumbering]) -> tuple[list[Change], dict[str, str]]:
    """What unpushed lines from before an earlier renumbering have to follow: the changed ids, and
    the old path of each file that was renamed with its new one. `now` are the renumberings that
    are being made."""
    known = past(root, base)
    view = functools.cache(functools.partial(within, root))

    def means(change: Renumbering, commit: str) -> bool | None:
        """The renumbering corrected the lines it had, and a line after it knows the new id."""
        if view(change.by, commit) or view(commit, change.by):
            return False
        own, pushed = (c != UNKNOWN and view(c, commit) for c in (change.own, change.pushed))
        if own != pushed:
            return own
        return None if own or not known_otherwise(change, commit) else False

    def known_otherwise(change: Renumbering, commit: str) -> bool:
        """Whether another item had the old id in the commit's view, or has it here and now."""
        same = [r for r in (*known, *now) if label_key(r.old) == label_key(change.old)]
        return any(not r.by or (r.own != UNKNOWN and view(r.own, commit)) for r in same)

    out = [
        Change(change.old, newest(change, [*known, *now]), functools.partial(means, change))
        for change in known
    ]
    return out, renamed_files(root, dict.fromkeys(change.by for change in known))


def renamed_files(root: Path, commits: dict[str, None]) -> dict[str, str]:
    """Old path -> newest path of the files these commits renamed, oldest commit first. A path that
    another file has now is left out."""
    out: dict[str, str] = {}
    for commit in commits:
        shown = ("-r", "-M", "--diff-filter=R", "--name-status", "--relative", "-z")
        names = git(root, "diff-tree", "--no-commit-id", *shown, commit).split("\0")
        pairs = dict(zip(names[1::3], names[2::3], strict=False))
        out = {old: pairs.get(new, new) for old, new in out.items()} | pairs
    return {old: new for old, new in out.items() if not (root / old).exists()}
