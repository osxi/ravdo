"""The lines of unpushed work that name an id, and rewriting them (ADR-0012, point 6).

A line is unpushed when a commit that the base branch lacks wrote it. What an id in it means depends
on what that commit had in view, which `Change.means` answers. A line whose id could mean either
item is left alone and listed for a person, and so is one that both sides have. A path to a renamed
file says which item it means, so links to it are corrected in every unpushed line.

Nothing here knows records or tasks: an id is any label with a prefix and a number. A number with a
point and another number after it, as in a subtask's id, is not one.
"""

import posixpath
import re
import subprocess
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

LABEL = re.compile(r"(?<!\w)([A-Za-z][A-Za-z0-9]*)-(\d+)(?!\w|\.\d)")


class Stopped(Exception):
    """The ids cannot be renumbered here."""


@dataclass(frozen=True)
class Change:
    """An item's id became `new`. `means(commit)` says what `old` means in a line that the commit
    wrote: True for that item, False for the other one, None when it could be either."""

    old: str
    new: str
    means: Callable[[str], bool | None] = field(compare=False)


@dataclass(frozen=True)
class Reference:
    path: str
    line: int
    text: str


@dataclass(frozen=True)
class Mention:
    """A line of unpushed work that names an old id or a renamed file. `follows` are the changes it
    follows, `unclear` those it might."""

    at: Reference
    follows: tuple[Change, ...] = ()
    unclear: tuple[Change, ...] = ()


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


def within(root: Path, commit: str, target: str) -> bool:
    """Whether `target` is the commit or comes after it."""
    return not git(root, "rev-list", "-n", "1", commit, f"^{target}")


def label_key(label: str) -> tuple[str, int]:
    prefix, _, number = label.rpartition("-")
    return prefix.upper(), int(number)


def with_number(label: str, number: int) -> str:
    """The label with another number, in the zero padding it was written in."""
    prefix, _, old = label.rpartition("-")
    return f"{prefix}-{str(number).zfill(len(old))}"


def labels(line: str) -> set[tuple[str, int]]:
    return {label_key(m[0]) for m in LABEL.finditer(line)}


def with_new_labels(line: str, changes: Iterable[Change]) -> str:
    """The line with each old label replaced, in the case and zero padding it was written in."""
    wanted = {label_key(c.old): label_key(c.new)[1] for c in changes}

    def swap(m: re.Match) -> str:
        number = wanted.get(label_key(m[0]))
        return m[0] if number is None else with_number(m[0], number)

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


def added_by_unpushed(root: Path, base: str, path: str) -> dict[str, set[str]]:
    """Line -> the unpushed commits that added it to the file, merges left out. Git would skip those
    of a side that left the merged file as the other side had it; --full-history keeps them."""
    commits = ("--full-history", "--no-merges", f"{base}..HEAD")
    shown = ("--format=%x00%H", "--no-color", "--no-ext-diff", "--no-textconv", "--text")
    log = git(root, "log", "-p", "-U0", *shown, *commits, "--", path)
    out: dict[str, set[str]] = {}
    for part in re.split(r"^\0(?=[0-9a-f]{40,64}$)", log, flags=re.M)[1:]:
        commit, *rest = lines(part)
        for line in rest:
            if line.startswith("+"):
                out.setdefault(line[1:], set()).add(commit)
    return out


def writers(root: Path, commits: str, path: str) -> dict[int, str]:
    """Line number -> the commit that wrote the line."""
    blame = git(root, "blame", "--porcelain", commits, "--", path)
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


def judged(at: Reference, named: list[Change], commit: str) -> Mention:
    """The mention of a line that `commit` wrote. An id that two changes may claim is unclear."""
    claims = [(change, change.means(commit)) for change in named]
    claims = [(change, sure) for change, sure in claims if sure is not False]
    keys = [label_key(change.old) for change, _ in claims]
    follows = [c for c, sure in claims if sure and keys.count(label_key(c.old)) == 1]
    unclear = [c for c, _ in claims if c not in follows]
    return Mention(at, tuple(follows), tuple(unclear))


def on_both_sides(at: Reference, named: list[Change], commits: Iterable[str]) -> Mention:
    """The mention of a line that the base branch has too: nobody can tell whose it is."""
    unclear = [c for c in named if any(c.means(commit) is not False for commit in commits)]
    return Mention(at, unclear=tuple(unclear))


def references(
    root: Path,
    base: str,
    changes: list[Change],
    renamed: Iterable[str],
    generated: Iterable[str] = (),
    pushed: Iterable[str] = (),
) -> list[Mention]:
    """The lines of unpushed work that name an old id of `changes` or a file in `renamed`. A pushed
    line is not among them, nor is any line of a file in `pushed` that is as the base has it."""
    unpushed = set(git(root, "rev-list", f"{base}..HEAD").split())
    by_label: dict[tuple[str, int], list[Change]] = {}
    for change in changes:
        by_label.setdefault(label_key(change.old), []).append(change)
    unnamed = dict.fromkeys(renamed, "")
    out = []
    for path, text in changed_files(root, base, generated):
        found = []
        for number, line in enumerate(lines(text), 1):
            named = [c for key in sorted(labels(line)) for c in by_label.get(key, ())]
            if named or with_new_names(line, path, root, unnamed) != line:
                found.append((Reference(path, number, line), named))
        if not found:
            continue
        on_base = git(root, "show", f"{base}:./{path}") if has(root, base, path) else None
        if path in pushed and on_base == text:
            continue
        pushed_lines = set(lines(on_base)) if on_base is not None else set()
        ours = added_by_unpushed(root, base, path) if on_base is not None else {}
        wrote = writers(root, f"{base}..HEAD", path)
        for at, named in found:
            if at.text in pushed_lines:
                mention = on_both_sides(at, named, ours.get(at.text, ()))
                out += [mention] if mention.unclear else []
            elif (commit := wrote.get(at.line)) in unpushed:
                out.append(judged(at, named, commit))
    return out


def rewrite(
    root: Path, mentions: list[Mention], moved: dict[str, str]
) -> tuple[list[str], list[Reference]]:
    """(files changed, references left for a person). `moved` maps each renamed file's old path to
    its new one."""
    stems = {old: PurePosixPath(new).stem for old, new in moved.items()}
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
            text[at] = with_new_labels(text[at], mention.follows)
            if labels(text[at]) & {label_key(c.old) for c in mention.unclear}:
                left.append(Reference(path, mention.at.line, text[at].removesuffix("\r")))
        after = "\n".join(text).encode("utf-8", "surrogateescape")
        if after != before:
            file.write_bytes(after)
            changed.append(path)
    return changed, left
