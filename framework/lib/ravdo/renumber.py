"""Ids that clash with a pushed one are renumbered in unpushed work (ADR-0012, points 6 and 7).

`run` works on a clean checkout whose HEAD holds the fetched base branch merged with the unpushed
work. It never fetches. The records store and the board change the item itself; this module finds
the clashes, picks the numbers, has the references rewritten (id_lines.py) and commits all of it at
once. In a second pass the lines that the first one rewrote would count as written with the pushed
item in view.

A line means the unpushed item, because its author could not know the pushed one. That does not hold
when its commit already had the pushed item, as a merge or anything after it does.

A task has two ids, its own and the roadmap id in its title, and either may clash. Unpushed work
that was forked before an earlier renumbering follows that too (renumber_past.py).
"""

import functools
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

from . import board_backend, config, records, records_store, recordshape, renumber_past, taskshape
from .id_lines import (
    LABEL,
    Change,
    Reference,
    Stopped,
    git,
    has,
    label_key,
    labels,
    lines,
    references,
    rewrite,
    with_number,
    within,
    writers,
)
from .renumber_past import UNKNOWN, Renumbering

VERB = "renumber"


@dataclass(frozen=True)
class Item:
    """A record or a task under one of its ids."""

    label: str
    path: str | None
    row: dict = field(compare=False)


@dataclass(frozen=True)
class Clash:
    """An unpushed item (`own`, its path) with an id of a `pushed` one. `change` gives the item all
    its new ids in its store and returns its new path. With `ambiguous` the id may also be one of
    another sort, so that no line can be said to mean this item."""

    old: str
    new: str
    pushed: str
    own: str
    change: Callable[[], str] = field(compare=False)
    ambiguous: bool = False


@dataclass(frozen=True)
class Outcome:
    changes: list[tuple[str, str]]
    unattributed: list[Reference]


def next_numbers(taken: Iterable[int], count: int) -> list[int]:
    start = max(taken, default=0) + 1
    return list(range(start, start + count))


def clashing_pairs(
    cfg: config.Config, base: str, store: str, noun: str, items: list[Item]
) -> list[tuple[Item, Item]]:
    """(pushed item, unpushed item) for each id that both have."""
    same_id: dict[object, list[Item]] = {}
    for item in items:
        key = label_key(item.label) if LABEL.fullmatch(item.label) else item.label.upper()
        same_id.setdefault(key, []).append(item)
    pairs = []
    for sharing in same_id.values():
        if len(sharing) < 2:
            continue
        label = sharing[0].label
        if any(item.path is None for item in sharing):
            raise Stopped(
                f"{store} has two {noun}s {label} without a `path`, so the pushed one "
                "cannot be told from the other. Renumber the unpushed one by hand"
            )
        pushed = [item for item in sharing if has(cfg.workflow, base, item.path)]
        own = [item for item in sharing if item not in pushed]
        if not pushed or not own:
            continue
        paths = ", ".join(sorted(item.path for item in own))
        if len(own) > 1:
            raise Stopped(f"{label} is pushed, and {paths} have it too. Renumber one by hand")
        if not LABEL.fullmatch(label):
            raise Stopped(f"{label} is pushed, and {paths} has it too. Renumber it by hand")
        pairs.append((pushed[0], own[0]))
    return pairs


def require_verb(store, noun: str, pairs: list[tuple[Item, Item]]) -> None:
    if pairs and not store.has(VERB):
        named = ", ".join(f"{own.path} ({own.label})" for _, own in pairs)
        raise Stopped(
            f"{store.label} has no `{VERB}` verb, and these unpushed {noun}s have the id of a "
            f"pushed one: {named}. Renumber them by hand"
        )


def new_labels(pairs: list[tuple[Item, Item]], items: list[Item]) -> dict[str, str]:
    """Unpushed item's path -> its new id: the next free numbers of each prefix."""
    out = {}
    taken = [label_key(item.label) for item in items if LABEL.fullmatch(item.label)]
    for prefix in dict.fromkeys(label_key(own.label)[0] for _, own in pairs):
        of_prefix = [own for _, own in pairs if label_key(own.label)[0] == prefix]
        numbers = next_numbers((n for p, n in taken if p == prefix), len(of_prefix))
        for own, number in zip(of_prefix, numbers, strict=True):
            out[own.path] = with_number(own.label, number)
    return out


def record_clashes(cfg: config.Config, base: str) -> list[Clash]:
    """The unpushed records with the id of a record on `base`, each with the next free number."""
    store = records_store.resolve(cfg)
    items = [Item(recordshape.label(r), r.get("path"), r) for r in store.list_with_clashes()]
    items.sort(key=lambda item: recordshape.KINDS.index(item.row["kind"]))
    pairs = clashing_pairs(cfg, base, store.label, "record", items)
    require_verb(store, "record", pairs)
    new = new_labels(pairs, items)
    return [
        Clash(
            old=own.label,
            new=new[own.path],
            pushed=pushed.path,
            own=own.path,
            change=functools.partial(move_record, store, own.row, label_key(new[own.path])[1]),
        )
        for pushed, own in pairs
    ]


def move_record(store: records_store.Store, rec: dict, number: int) -> str:
    new = recordshape.identifier(rec["kind"], number)
    moved = store.call(VERB, rec["id"], new, payload={"path": rec["path"]})["record"]
    if "path" not in moved:
        raise store.fail(VERB, "the renumbered record has no path")
    return moved["path"]


def task_clashes(cfg: config.Config, base: str) -> list[Clash]:
    """The unpushed tasks with the id or the roadmap id of a task on `base`: a clash for each of
    the two, and both change in one call."""
    board = board_backend.resolve(cfg)
    rows = board.list_with_paths()
    ids = [Item(task["id"], path, task) for task, path in rows]
    roadmaps = [
        Item(roadmap, path, task)
        for task, path in rows
        if (roadmap := taskshape.roadmap_id(task["title"]))
    ]
    id_pairs = clashing_pairs(cfg, base, board.label, "task", ids)
    roadmap_pairs = clashing_pairs(cfg, base, board.label, "task", roadmaps)
    pairs = [*id_pairs, *roadmap_pairs]
    require_verb(board, "task", pairs)
    for _, own in pairs:
        if own.row["status"] == "In Progress":
            raise Stopped(
                f"{own.label} is pushed, and {own.path} has it too and is In Progress. The id of "
                "a task with a worker does not change; finish or release it, or renumber it by hand"
            )
    new_ids, new_roadmaps = new_labels(id_pairs, ids), new_labels(roadmap_pairs, roadmaps)
    prefixes = {item.label.rpartition("-")[0].upper() for item in ids}
    mixed = prefixes & {item.label.rpartition("-")[0].upper() for item in roadmaps}
    changes = {
        own.path: functools.partial(
            board.renumber,
            own.row["id"],
            new_ids.get(own.path, own.row["id"]),
            own.path,
            new_roadmaps.get(own.path),
        )
        for _, own in pairs
    }
    return [
        Clash(
            old=own.label,
            new=new[own.path],
            pushed=pushed.path,
            own=own.path,
            change=changes[own.path],
            ambiguous=label_key(own.label)[0] in mixed,
        )
        for found, new in ((id_pairs, new_ids), (roadmap_pairs, new_roadmaps))
        for pushed, own in found
    ]


def adding_commits(root: Path, base: str, path: str) -> list[str]:
    """The commits of the base branch that added the file, newest first."""
    chosen = ("--full-history", "--diff-filter=A", "--no-renames", base)
    return git(root, "log", "--format=%H", *chosen, "--", path).split()


def change_of(root: Path, base: str, clash: Clash) -> Change:
    """What the old id means in a line. The pushed file being there is no proof that its item was:
    where a file is named after its id, an unpushed commit had its own file of that name."""
    added = adding_commits(root, base, clash.pushed)

    @functools.cache
    def means(commit: str) -> bool | None:
        knew_pushed = has(root, commit, clash.pushed) and (
            not added or any(within(root, one, commit) for one in added)
        )
        return None if knew_pushed or clash.ambiguous else True

    return Change(clash.old, clash.new, means)


def origins(root: Path, base: str, clash: Clash) -> Renumbering:
    """The clash with the commits that gave the id to each of the two items."""
    text = lines((root / clash.own).read_text(encoding="utf-8", errors="surrogateescape"))
    naming = [n for n, line in enumerate(text, 1) if label_key(clash.old) in labels(line)]
    wrote = writers(root, f"{base}..HEAD", clash.own) if naming else {}
    own = wrote.get(naming[0], UNKNOWN) if naming else UNKNOWN
    added = [] if clash.ambiguous else adding_commits(root, base, clash.pushed)
    return Renumbering(clash.old, clash.new, own, added[-1] if added else UNKNOWN)


def message(renumberings: list[Renumbering]) -> str:
    if not renumberings:
        return "Follow ids that were renumbered after this work was forked\n"
    subject = "Renumber ids that a pushed commit already uses"
    return f"{subject}\n\n{renumber_past.told(renumberings)}"


def require_merged(root: Path, base: str) -> None:
    if git(root, "status", "--porcelain", "--untracked-files=no"):
        raise Stopped(f"{root} has uncommitted changes; commit the merge before renumbering")
    if not within(root, base, "HEAD"):
        raise Stopped(f"{base} is not merged into HEAD in {root}; merge it before renumbering")


def move(root: Path, clashes: list[Clash]) -> dict[str, str]:
    """Give each item its new ids; returns its old path -> its new one."""
    moved = {}
    for clash in clashes:
        if clash.own in moved:
            continue
        before = (root / clash.own).read_bytes().count(b"\n")
        moved[clash.own] = clash.change()
        if (root / moved[clash.own]).read_bytes().count(b"\n") != before:
            raise Stopped(
                f"`{VERB}` moved the lines of {clash.own}, so references cannot be corrected"
            )
    return moved


def run(cfg: config.Config, base: str) -> Outcome:
    """Renumber the unpushed records and tasks that clash with one on `base`, and correct unpushed
    lines from before an earlier renumbering, in one commit. Without anything to change nothing is
    written. Stopped comes before the first write unless git or a store fails later."""
    root = cfg.workflow
    require_merged(root, base)
    clashes = [*record_clashes(cfg, base), *task_clashes(cfg, base)]
    made = [origins(root, base, clash) for clash in clashes]
    late, late_files = renumber_past.changes(root, base, made)
    if not clashes and not late:
        return Outcome([], [])
    index = records.index_path(cfg)
    generated = [index] if index else []
    changes = [*(change_of(root, base, clash) for clash in clashes), *late]
    renamed = {*late_files, *(clash.own for clash in clashes)}
    mentions = references(
        root, base, changes, renamed, generated, pushed=[clash.pushed for clash in clashes]
    )
    now = move(root, clashes)
    moved = {old: now.get(new, new) for old, new in late_files.items()} | now
    changed, left = rewrite(root, mentions, moved)
    if now or changed:
        records.sync(cfg)
        git(root, "add", "-A", "--", *sorted({*now, *now.values(), *changed, *generated}))
        git(root, "commit", "-q", "-m", message(made))
    followed = {(c.old, c.new) for mention in mentions for c in mention.follows}
    told = [(clash.old, clash.new) for clash in clashes]
    return Outcome([*told, *sorted(followed - {*told})], left)
