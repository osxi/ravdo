"""Ids and generated files where the clones of a shared main branch meet (ADR-0012, point 6).

`Ids` is the part of the shared bench (worker_shared_land.py) that keeps two clones' records and
tasks apart, all of it in the temporary worktree:

- `apart` runs before a merge. A board that names a task's file after its id alone has one file for
  two tasks, which git would call a conflict. The file of the unpushed one gets another name first,
  in a commit of its own on that side, so that git still knows who wrote its lines.
- `settle_generated` takes the records index out of a conflict: it is made from the records.
- `renumber` runs once everything is merged. It gives unpushed ids that clash new numbers
  (renumber.py), makes the index anew and prints each change.

`EXACT_RENAMES` rather than `no-renames`, which git's `ort` strategy accepts and ignores (seen in
2.47).

In a linked project the bench holds the code repository, which has no ids, and this does nothing.
"""

import contextlib
from pathlib import PurePosixPath

from . import adapter, board_backend, records, records_store, renumber, shared_main, worker_land
from .taskshape import SET_ASIDE

ASIDE = "Set aside unpushed tasks whose file a pushed task has"
REFRESHED = "Refresh the records index"
EXACT_RENAMES = ("-X", "find-renames=100%")


class Ids(worker_land.Bench):
    def __init__(self, *args):
        super().__init__(*args)
        self.told: set[str] = set()
        self.has_aside = False

    def renumber(self, theirs: str) -> None:
        """Give unpushed ids that `theirs`, the remote's commit, also has new numbers. Nothing is
        checked yet, so a commit made here is judged like any other."""
        if self.main.linked:
            return
        try:
            done = renumber.run(self.cfg, theirs)
            self.refresh_index()
        except (renumber.Stopped, adapter.AdapterError) as err:
            raise shared_main.Stop(
                f"an id is used twice and cannot be changed here: {err}. Commit the correction on "
                f"{self.name} and run the same command again"
            ) from None
        for old, new in done.changes:
            self.tell(f"renumbered: {old} -> {new}")
        for at in done.unattributed:
            self.tell(f"check by hand, the id may be the old or the new one: {at.path}: {at.text}")

    def tell(self, line: str) -> None:
        """Print a line once: each round of merging finds the same ones again."""
        if line not in self.told:
            self.told.add(line)
            print(line, flush=True)

    def refresh_index(self) -> None:
        index = records.index_path(self.cfg)
        if not index or not self.ask(self.project, "ls-files", "--", index):
            return
        records_store.resolve(self.cfg).call("sync")
        if self.ask(self.project, "diff", "--name-only", "HEAD", "--", index):
            self.ask(self.project, "commit", "-q", "-m", REFRESHED, "--", index)

    def settle_generated(self, unmerged: str) -> str:
        """The unmerged paths without the records index. `refresh_index` makes it right later."""
        index = None if self.main.linked or not unmerged else records.index_path(self.main)
        if not index:
            return unmerged
        path, left = f"{self.prefix}{index}", unmerged.splitlines()
        if path not in left:
            return unmerged
        self.ask(self.top, "checkout", "--ours", "--", path)
        self.ask(self.top, "add", "--", path)
        return "\n".join(name for name in left if name != path)

    def join(self, commit: str) -> None:
        with self.apart(commit) as what:
            super().join(what)

    @contextlib.contextmanager
    def apart(self, commit: str):
        """What to merge for `commit`. Once tasks were set aside, git may not pair files that are
        only similar: two tasks look alike, and an edit of one could land in the other's file."""
        what = commit if self.main.linked else self.without_shared_files(commit)
        self.has_aside = self.has_aside or what != commit
        self.strategy = EXACT_RENAMES if self.has_aside else ()
        try:
            yield what
        finally:
            self.strategy = ()

    def without_shared_files(self, commit: str) -> str:
        """The commit, or one after it in which no task file has the path of another task's file in
        HEAD. An earlier one for this side is used again, and so its tasks do not come twice."""
        here = self.ask(self.top, "rev-parse", "HEAD")
        start = self.set_aside_before(commit)
        twice = self.added_twice(here, start)
        if start == commit and not twice:
            return commit
        self.ask(self.top, "checkout", "-q", "--detach", start)
        if not self.within(commit, start) and self.git(self.top, *shared_main.MERGE, commit)[0]:
            self.git(self.top, "merge", "--abort")
            self.ask(self.top, "checkout", "-q", "--detach", here)
            return commit
        self.set_aside(self.added_twice(here, "HEAD"))
        made = self.ask(self.top, "rev-parse", "HEAD")
        self.ask(self.top, "checkout", "-q", "--detach", here)
        return made

    def set_aside_before(self, commit: str) -> str:
        """The newest commit made by `apart` for this side: apart from such commits it holds
        nothing that `commit` lacks."""
        chosen = ("--format=%H", f"--grep=^{ASIDE}$", self.made or "HEAD", "HEAD", f"^{commit}")
        for found in self.ask(self.top, "log", *chosen).split():
            extra = self.ask(self.top, "log", "--no-merges", "--format=%s", found, f"^{commit}")
            if set(extra.splitlines()) == {ASIDE}:
                return found
        return commit

    def added_twice(self, here: str, commit: str) -> list[str]:
        """The board and records files that both sides added since they parted, with other text."""
        if not self.board:
            return []
        bases = self.git(self.top, "merge-base", "--all", here, commit)[1].split()
        both: set[str] | None = None
        for base in bases:
            for side in (here, commit):
                shown = ("--name-only", "--no-renames", "--diff-filter=A", "-z", base, side)
                added = self.ask(self.top, "diff", *shown, "--", *self.board).split("\0")
                both = set(added) if both is None else both & set(added)
        return [
            path
            for path in sorted((both or set()) - {""})
            if self.ask(self.top, "rev-parse", f"{here}:{path}")
            != self.ask(self.top, "rev-parse", f"{commit}:{path}")
        ]

    def set_aside(self, paths: list[str]) -> None:
        """Rename those of `paths` that are task files, in a commit on HEAD."""
        if not paths:
            return
        try:
            rows = board_backend.resolve(self.cfg).list_with_paths()
        except adapter.AdapterError as err:
            raise shared_main.Stop(f"cannot read the tasks of {self.name}: {err}") from None
        tasks = {f"{self.prefix}{path}" for _, path in rows if path}
        moving = [PurePosixPath(path) for path in paths if path in tasks]
        for path in moving:
            aside = path.with_name(f"{path.stem}{SET_ASIDE}{path.suffix}")
            self.ask(self.top, "mv", "--", str(path), str(aside))
        if moving:
            self.ask(self.top, "commit", "-q", "-m", ASIDE)
