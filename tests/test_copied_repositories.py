"""`support.copy_repositories`: a copy stands alone, and the template stays as built (RV-437).

The checks run on every set of repositories that the worker tests copy, so that a remote, a worktree
or a setting that still names the template is found here. Without them such a test would pass while
it pushes into the template that the next test starts from.
"""

import os
import shutil
import unittest
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import support
import test_headless as headless
import test_worker as worker
import test_worker_finish as finish
import test_worker_land as land
import test_worker_refresh as refresh
import test_worker_shared_finish as shared
import test_worker_shared_linked as linked
import test_worker_two_repositories as two

git = support.git
COPIED = (
    (worker.build, {}),
    (worker.build, headless.HeadlessBase().committed()),
    (finish.build,),
    (refresh.build,),
    (land.build, land.GOOD),
    (shared.build, shared.FILES),
    (shared.build_with_worker, shared.FILES),
    (linked.build, linked.FLOW),
    (two.build,),
    (two.build_with_worker,),
)
TEMPLATES = b"ravdo-template-"


def repositories(at: Path) -> list[Path]:
    """Every checkout, worktree and bare repository in `at`."""
    checkouts = {path.parent for path in at.rglob(".git")}
    return sorted(checkouts | {path for path in at.rglob("*.git") if path.name != ".git"})


def named_paths(at: Path) -> Iterator[tuple[str, Path]]:
    """(what names it, path) for each absolute path that git or the file system would follow."""
    for path in at.rglob("*"):
        if path.is_symlink():
            yield f"link {path.name}", path.parent / path.readlink()
    for repo in repositories(at):
        for line in git(repo, "config", "--local", "--list").splitlines():
            name, _, value = line.partition("=")
            if value.startswith("/"):
                yield name, Path(value)
        for line in git(repo, "worktree", "list", "--porcelain").splitlines():
            if line.startswith("worktree "):
                yield "worktree", Path(line.removeprefix("worktree "))
        yield "git directory", Path(git(repo, "rev-parse", "--absolute-git-dir"))


def files_that_name_a_template(at: Path) -> list[str]:
    files = (path for path in at.rglob("*") if path.is_file() and not path.is_symlink())
    return [str(path.relative_to(at)) for path in files if TEMPLATES in path.read_bytes()]


def contents(at: Path) -> dict[str, tuple[int, bytes | str]]:
    """Every file and link in `at` with its mode."""
    return {
        str(path.relative_to(at)): (
            path.lstat().st_mode,
            os.readlink(path) if path.is_symlink() else path.read_bytes(),
        )
        for path in at.rglob("*")
        if path.is_symlink() or path.is_file()
    }


class CopyTest(unittest.TestCase):
    def copy(self, build, *args) -> Path:
        at = support.mkdtemp() / "copy"
        support.copy_repositories(at, build, *args)
        return at

    def test_no_copy_names_a_path_outside_itself(self):
        framework, seen = ("link .ravdo", support.REPO / "framework"), set()
        for build, *args in COPIED:
            at = self.copy(build, *args)
            named = set(named_paths(at)) - {framework}
            seen |= {what for what, _ in named}
            with self.subTest(f"{build.__module__}.{build.__name__}"):
                outside = {(what, str(p)) for what, p in named if not p.is_relative_to(at)}
                self.assertEqual(outside, set())
                self.assertEqual({str(path) for _, path in named if not path.exists()}, set())
                self.assertEqual(files_that_name_a_template(at), [])
        self.assertLessEqual({"remote.origin.url", "ravdo.workflow", "worktree"}, seen)

    def test_a_template_reached_through_a_link_is_not_named_either(self):
        """macOS: the folder for temporary files is behind one. Git stores a remote as it was given
        and a worktree resolved."""
        real, home = support.mkdtemp(), support.mkdtemp()
        (home / "link").symlink_to(real)
        made, at = home / "link/t", home / "copy"
        two.build(made)
        git(made / "code", "worktree", "add", "-qb", two.BRANCH, str(made / "wt"))
        shutil.copytree(made, at, symlinks=True)
        support.repoint(at, made)
        named = {path for what, path in named_paths(at) if what != "link .ravdo"}
        self.assertEqual({str(path) for path in named if not path.is_relative_to(at)}, set())

    @patch.dict(support.TEMPLATES, clear=True)
    def test_work_in_a_copy_does_not_change_the_template(self):
        """With templates of its own, which no other test can have changed before: that of the copy
        and the one it was itself copied from."""
        made = [support.prepared(build) for build in (two.build, two.build_with_worker)]
        before = [contents(path) for path in made]
        at = self.copy(two.build_with_worker)
        code, workflow, wt = at / "code", at / "workflow", at / "wt"
        self.assertTrue([contents(path) for path in made] == before, "the copy changed it")
        (wt / "a.txt").write_text("changed\n")
        git(wt, "commit", "-qam", "change a file")
        git(code, "merge", "-q", "--no-ff", "-m", "merge", two.BRANCH)
        git(code, "worktree", "remove", "--force", str(wt))
        git(code, "config", "ravdo.workflow", "elsewhere")
        (workflow / two.TASK_FILE).write_text("changed\n")
        git(workflow, "commit", "-qam", "change the task")
        for repo in (code, workflow):
            git(repo, "push", "-q")
        self.assertTrue([contents(path) for path in made] == before, "work in the copy changed it")
        for repo in (code, workflow):
            pushed = git(at / f"{repo.name}.git", "rev-parse", "main")
            self.assertEqual(pushed, git(repo, "rev-parse", "HEAD"))

    def test_every_commit_of_a_template_has_the_fixed_date(self):
        at, fixed = self.copy(two.build_with_worker), datetime.fromisoformat(support.COMMIT_DATE)
        for repo in (at / "code", at / "workflow"):
            seconds = git(repo, "log", "--all", "--format=%at %ct").split()
            self.assertEqual({int(value) for value in seconds}, {int(fixed.timestamp())})


if __name__ == "__main__":
    unittest.main()
