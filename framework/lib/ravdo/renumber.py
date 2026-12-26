"""Ids that clash with a pushed one are renumbered in unpushed work (ADR-0012, points 6 and 7).

`run` works on a clean checkout whose HEAD holds the fetched base branch merged with the unpushed
work. It never fetches. The store changes the item itself; this module finds the clash, picks the
number, rewrites the references and commits.

A line is unpushed when a commit that the base branch lacks wrote it. Such a line means the unpushed
item, because its author could not know the pushed one. That does not hold when the commit already
had the pushed item, as a merge or anything after it does, or when both sides have the same line.
Those lines are left alone and listed for a person. A path to the
renamed file says which item it means, so links to it are corrected in every unpushed line.

`Clash` knows nothing about records: `references`, `rewrite` and `message` serve any item whose
label is a prefix and a number.
"""

import functools
import posixpath
import re
import subprocess
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from . import config, records, records_store, recordshape

LABEL = re.compile(r"(?<!\w)([A-Za-z][A-Za-z0-9]*)-(\d+)(?!\w)")
VERB = "renumber"


class Stopped(Exception):
    """The ids cannot be renumbered here."""


@dataclass(frozen=True)
class Clash:
    """An unpushed item (`own`, its path) with the id of a `pushed` one. `change` gives it the new
    id in its store and returns its new path."""

    old: str
    new: str
    pushed: str
    own: str
    change: Callable[[], str] = field(compare=False)


@dataclass(frozen=True)
class Reference:
    path: str
    line: int
    text: str


@dataclass(frozen=True)
class Outcome:
    changes: list[tuple[str, str]]
    unattributed: list[Reference]


@dataclass(frozen=True)
class Mention:
    """A line of unpushed work that names a clashing id or the file that has it."""

    at: Reference
    attributed: bool


def git(root: Path, *args: str) -> str:
    """What git prints, byte for byte; Stopped when it fails."""
    done = subprocess.run(
        ["git", "--literal-pathspecs", "-c", "blame.ignoreRevsFile=", "-C", str(root), *args],
        capture_output=True,
        check=False,
    )
    if done.returncode:
        detail = done.stderr.decode("utf-8", "replace").strip()
        raise Stopped(f"git {args[0]} failed in {root}: {detail}")
    return decoded(done.stdout)


def decoded(data: bytes) -> str:
    return data.decode("utf-8", "surrogateescape")


def lines(text: str) -> list[str]:
    """The lines as git counts them, without the end of a CRLF line."""
    return [line.removesuffix("\r") for line in text.split("\n")]


def has(root: Path, commit: str, path: str) -> bool:
    return bool(git(root, "ls-tree", "-z", "--name-only", commit, "--", path))


def next_numbers(taken: Iterable[int], count: int) -> list[int]:
    start = max(taken, default=0) + 1
    return list(range(start, start + count))


def label_key(label: str) -> tuple[str, int]:
    prefix, _, number = label.rpartition("-")
    return prefix.upper(), int(number)


def labels(line: str) -> set[tuple[str, int]]:
    return {(m[1].upper(), int(m[2])) for m in LABEL.finditer(line)}


def with_new_labels(line: str, clashes: list[Clash]) -> str:
    """The line with each old label replaced, in the case and zero padding it was written in."""
    wanted = {label_key(c.old): label_key(c.new)[1] for c in clashes}

    def swap(m: re.Match) -> str:
        number = wanted.get((m[1].upper(), int(m[2])))
        return m[0] if number is None else f"{m[1]}-{str(number).zfill(len(m[2]))}"

    return LABEL.sub(swap, line)


def with_new_names(line: str, at: str, root: Path, stems: dict[str, str]) -> str:
    """The line, from the file `at`, with the file name of each path in `stems` replaced, with or
    without its extension. Another folder may have a file of the same name: the folder written
    before the name decides, and without one a file of that name beside `at` does."""
    for own, new in stems.items():
        path = PurePosixPath(own)
        if path.stem not in line:
            continue

        def swap(m: re.Match, own=own, path=path, new=new) -> str:
            folders = [part for part in m[1].split("/") if part not in ("", ".", "..")]
            if folders:
                meant = folders[-1] == path.parent.name
            else:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(at), m[1], path.name))
                meant = target == own or not (root / target).is_file()
            return m[1] + new if meant else m[0]

        name = rf"((?:[^\s/()\[\]<>\"'`]+/)*)(?<![\w-]){re.escape(path.stem)}(?![\w-])"
        line = re.sub(name, swap, line)
    return line


def record_clashes(cfg: config.Config, base: str) -> list[Clash]:
    """The unpushed records with the id of a record on `base`, each with the next free number."""
    store = records_store.resolve(cfg)
    rows = store.list_with_clashes()
    pairs = clashing_pairs(cfg, base, store, rows)
    if pairs and not store.has(VERB):
        named = ", ".join(f"{own['path']} ({recordshape.label(own)})" for _, own in pairs)
        raise Stopped(
            f"{store.label} has no `{VERB}` verb, and these unpushed records have the id of a "
            f"pushed one: {named}. Renumber them by hand"
        )
    out = []
    for kind in recordshape.KINDS:
        of_kind = [pair for pair in pairs if pair[1]["kind"] == kind]
        numbers = next_numbers((r["number"] for r in rows if r["kind"] == kind), len(of_kind))
        for (pushed, own), number in zip(of_kind, numbers, strict=True):
            out.append(
                Clash(
                    old=recordshape.label(own),
                    new=recordshape.label({**own, "number": number}),
                    pushed=pushed["path"],
                    own=own["path"],
                    change=functools.partial(move_record, store, own, number),
                )
            )
    return out


def clashing_pairs(
    cfg: config.Config, base: str, store: records_store.Store, rows: list[dict]
) -> list[tuple[dict, dict]]:
    """(pushed record, unpushed record) for each id that both have."""
    same_id: dict[str, list[dict]] = {}
    for rec in rows:
        same_id.setdefault(rec["id"], []).append(rec)
    pairs = []
    for sharing in same_id.values():
        if len(sharing) < 2:
            continue
        label = recordshape.label(sharing[0])
        if any("path" not in rec for rec in sharing):
            raise Stopped(
                f"{store.label} has two records {label} without a `path`, so the pushed one "
                "cannot be told from the other. Renumber the unpushed one by hand"
            )
        pushed = [rec for rec in sharing if has(cfg.workflow, base, rec["path"])]
        own = [rec for rec in sharing if rec not in pushed]
        if not pushed or not own:
            continue
        if len(own) > 1:
            paths = ", ".join(sorted(rec["path"] for rec in own))
            raise Stopped(f"{label} is pushed, and {paths} have it too. Renumber one by hand")
        pairs.append((pushed[0], own[0]))
    return pairs


def move_record(store: records_store.Store, rec: dict, number: int) -> str:
    new = recordshape.identifier(rec["kind"], number)
    moved = store.call(VERB, rec["id"], new, payload={"path": rec["path"]})["record"]
    if "path" not in moved:
        raise store.fail(VERB, "the renumbered record has no path")
    return moved["path"]


def added_by_unpushed(root: Path, base: str, path: str) -> set[str]:
    """The lines that unpushed commits added to the file, merges left out. Git would skip those of a
    side that left the merged file as the other side had it; --full-history keeps them."""
    commits = ("--full-history", "--no-merges", f"{base}..HEAD")
    shown = ("--format=", "--no-color", "--no-ext-diff", "--no-textconv", "--text")
    log = git(root, "log", "-p", "-U0", *shown, *commits, "--", path)
    return {line[1:] for line in lines(log) if line.startswith("+")}


def writers(root: Path, base: str, path: str) -> dict[int, str]:
    """Line number -> the commit that wrote the line."""
    blame = git(root, "blame", "--porcelain", f"{base}..HEAD", "--", path)
    heads = re.finditer(r"^([0-9a-f]{40,64}) \d+ (\d+)", blame, re.M)
    return {int(m[2]): m[1] for m in heads}


def changed_files(root: Path, base: str, generated: Iterable[str]) -> list[tuple[str, str]]:
    """(path, text) of the text files that unpushed commits or their merges touched. One that ends
    as the base branch has it counts too: both sides may have made the same change."""
    shown = ("--name-only", "-z", "--no-renames", "--relative")
    merged = git(root, "diff", *shown, base, "HEAD")
    written = git(root, "log", "--format=", "--no-merges", *shown, f"{base}..HEAD")
    out = []
    for path in sorted({name.strip("\n") for name in (merged + "\0" + written).split("\0")} - {""}):
        file = root / path
        if path not in generated and file.is_file() and not file.is_symlink():
            text = decoded(file.read_bytes())
            if "\0" not in text:
                out.append((path, text))
    return out


def references(
    root: Path, base: str, clashes: list[Clash], generated: Iterable[str] = ()
) -> list[Mention]:
    """The lines of unpushed work that name a clash. A pushed line is not among them."""
    unpushed = set(git(root, "rev-list", f"{base}..HEAD").split())
    by_label = {label_key(c.old): c for c in clashes}
    unnamed = {c.own: "" for c in clashes}

    @functools.cache
    def knew_pushed(commit: str, pushed: str) -> bool:
        return has(root, commit, pushed)

    out = []
    for path, text in changed_files(root, base, generated):
        found = []
        for number, line in enumerate(lines(text), 1):
            named = [by_label[key] for key in labels(line) if key in by_label]
            if named or with_new_names(line, path, root, unnamed) != line:
                found.append((Reference(path, number, line), named))
        if not found:
            continue
        on_base = has(root, base, path)
        pushed_lines = set(lines(git(root, "show", f"{base}:./{path}"))) if on_base else set()
        ours = added_by_unpushed(root, base, path) if on_base else set()
        wrote = writers(root, base, path)
        for at, named in found:
            if at.text in pushed_lines:
                if named and at.text in ours:
                    out.append(Mention(at, attributed=False))
            elif (commit := wrote.get(at.line)) in unpushed:
                guess = any(knew_pushed(commit, clash.pushed) for clash in named)
                out.append(Mention(at, attributed=not guess))
    return out


def rewrite(
    root: Path, mentions: list[Mention], clashes: list[Clash], moved: dict[str, str]
) -> tuple[list[str], list[Reference]]:
    """(files changed, references left for a person). `moved` maps each item's old path to its
    new one."""
    stems = {old: PurePosixPath(new).stem for old, new in moved.items()}
    old_labels = {label_key(c.old) for c in clashes}
    by_path: dict[str, list[Mention]] = {}
    for mention in mentions:
        by_path.setdefault(moved.get(mention.at.path, mention.at.path), []).append(mention)
    changed, left = [], []
    for path, found in by_path.items():
        file = root / path
        before = file.read_bytes()
        text = decoded(before).split("\n")
        for mention in found:
            at = mention.at.line - 1
            text[at] = with_new_names(text[at], path, root, stems)
            if mention.attributed:
                text[at] = with_new_labels(text[at], clashes)
            elif labels(text[at]) & old_labels:
                left.append(Reference(path, mention.at.line, text[at].removesuffix("\r")))
        after = "\n".join(text).encode("utf-8", "surrogateescape")
        if after != before:
            file.write_bytes(after)
            changed.append(path)
    return changed, left


def message(clashes: list[Clash]) -> str:
    told = "".join(f"Renumbered: {c.old} -> {c.new}\n" for c in clashes)
    return f"Renumber ids that a pushed commit already uses\n\n{told}"


def require_merged(root: Path, base: str) -> None:
    if git(root, "status", "--porcelain", "--untracked-files=no"):
        raise Stopped(f"{root} has uncommitted changes; commit the merge before renumbering")
    if git(root, "rev-list", "-n", "1", base, "^HEAD"):
        raise Stopped(f"{base} is not merged into HEAD in {root}; merge it before renumbering")


def run(cfg: config.Config, base: str) -> Outcome:
    """Renumber the unpushed records that clash with one on `base`, in one commit. Without a clash
    nothing is written. Stopped comes before the first write unless git itself fails later."""
    root = cfg.workflow
    require_merged(root, base)
    clashes = record_clashes(cfg, base)
    if not clashes:
        return Outcome([], [])
    index = records.index_path(cfg)
    generated = [index] if index else []
    mentions = references(root, base, clashes, generated)
    moved = {clash.own: clash.change() for clash in clashes}
    changed, left = rewrite(root, mentions, clashes, moved)
    records.sync(cfg)
    git(root, "add", "-A", "--", *sorted({*moved, *moved.values(), *changed, *generated}))
    git(root, "commit", "-q", "-m", message(clashes))
    return Outcome([(c.old, c.new) for c in clashes], left)
