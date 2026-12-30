"""Which framework files an install copies, and which ones its lock lists: names, order, contents,
modes, links and caches."""

import contextlib
import hashlib
import os
import shutil
import stat
import unittest
from pathlib import Path
from unittest.mock import patch

import support
from ravdo import init, install, lock

PLAIN = "sample\n"
LOOKALIKES = ("docs/.pyc", "docs/notes__pycache__old.md", "docs/pyc")
IN_PATH_ORDER = [
    "VERSION",
    "docs/.pyc",
    "docs/a guide/first steps.md",
    "docs/größe/überblick – 日本.md",
    "docs/notes__pycache__old.md",
    "docs/pyc",
    "presets/go/deep/er/tool",
    "presets/go/go-tool",
    "presets/go-extra/tool",
    "presets/go.toml",
    "worker/claude-settings.json",
    "worker/codex-worker.rules",
]
CACHES = (
    "lib/__pycache__/module.cpython-312.pyc",
    "lib/__pycache__/notes.txt",
    "lib/stray.pyc",
)


def fill(folder: Path, names) -> Path:
    for name in names:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{name}\n", encoding="utf-8")
    return folder


def installed(names) -> list[str]:
    return [f".ravdo/{name}" for name in names]


def everything_below(folder: Path) -> set[str]:
    return {path.relative_to(folder).as_posix() for path in folder.rglob("*")}


def sha256(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()


class FrameworkFilesTestCase(unittest.TestCase):
    def setUp(self):
        self.base = support.mkdtemp()
        self.target = self.base / "a project"
        self.outside = self.base / "outside"
        self.outside.mkdir()
        (self.outside / "note.md").write_text(PLAIN)


class CopyTest(FrameworkFilesTestCase):
    def setUp(self):
        super().setUp()
        self.source = self.base / "checkout/framework"

    def copy(self, agents=("claude", "codex")) -> list[str]:
        with patch.object(init, "FRAMEWORK", self.source):
            return install.copy_framework(self.target, list(agents))

    def test_every_file_is_copied_and_named_in_path_order(self):
        fill(self.source, IN_PATH_ORDER)
        self.assertEqual(self.copy(), installed(IN_PATH_ORDER))
        for name in IN_PATH_ORDER:
            copied = (self.target / ".ravdo" / name).read_text(encoding="utf-8")
            self.assertEqual(copied, f"{name}\n")

    def test_modes_are_kept_also_over_an_older_copy(self):
        modes = {"ravdo": 0o755, "private": 0o600, "plain": 0o644}
        fill(self.source, modes)
        for name, mode in modes.items():
            (self.source / name).chmod(mode)
        fill(self.target / ".ravdo", ["ravdo"])
        self.copy()
        for name, mode in modes.items():
            copied = self.target / ".ravdo" / name
            self.assertEqual(stat.S_IMODE(copied.stat().st_mode), mode, name)
            self.assertEqual(copied.read_text(), f"{name}\n")

    def test_the_worker_file_of_a_skipped_agent_is_left_out(self):
        fill(self.source, IN_PATH_ORDER)
        for agent, skipped in (
            ("claude", "worker/codex-worker.rules"),
            ("codex", "worker/claude-settings.json"),
        ):
            with self.subTest(agent=agent):
                self.target = self.base / agent
                expected = [name for name in IN_PATH_ORDER if name != skipped]
                self.assertEqual(self.copy([agent]), installed(expected))
                self.assertFalse((self.target / ".ravdo" / skipped).exists())

    def test_caches_are_left_out_and_empty_folders_are_not_made(self):
        fill(self.source, ["lib/module.py", *CACHES])
        (self.source / "empty").mkdir()
        self.assertEqual(self.copy(), installed(["lib/module.py"]))
        self.assertEqual(everything_below(self.target / ".ravdo"), {"lib", "lib/module.py"})

    def test_a_checkout_inside_a_cache_folder_is_still_copied(self):
        self.source = fill(self.base / "__pycache__/framework", ["VERSION"])
        self.assertEqual(self.copy(), installed(["VERSION"]))

    def test_a_link_to_a_file_becomes_a_file_and_one_to_a_folder_is_left_out(self):
        fill(self.source, ["VERSION"])
        (self.source / "note.md").symlink_to(self.outside / "note.md")
        (self.source / "linked").symlink_to(self.outside, target_is_directory=True)
        self.assertEqual(self.copy(), installed(["VERSION", "note.md"]))
        copied = self.target / ".ravdo/note.md"
        self.assertFalse(copied.is_symlink())
        self.assertEqual(copied.read_text(), PLAIN)
        self.assertEqual(everything_below(self.target / ".ravdo"), {"VERSION", "note.md"})

    def test_a_link_to_nothing_stops_the_copy_after_the_files_before_it(self):
        fill(self.source, ["a", "c"])
        (self.source / "b").symlink_to(self.outside / "missing")
        with self.assertRaises(FileNotFoundError):
            self.copy()
        self.assertEqual(everything_below(self.target / ".ravdo"), {"a"})

    def test_a_file_where_a_folder_must_go_stops_the_copy(self):
        fill(self.source, ["docs/guide.md"])
        fill(self.target / ".ravdo", ["docs"])
        with self.assertRaises(FileExistsError):
            self.copy()

    def test_a_copy_onto_the_checkouts_own_file_names_both_paths(self):
        fill(self.source, ["VERSION"])
        own, link = self.source / "VERSION", self.target / ".ravdo/VERSION"
        link.parent.mkdir(parents=True)
        link.symlink_to(own)
        with self.assertRaises(shutil.SameFileError) as caught:
            self.copy()
        self.assertEqual(str(caught.exception), f"{own!r} and {link!r} are the same file")
        self.assertEqual(own.read_text(), "VERSION\n")

    def test_a_relative_checkout_and_target_give_the_same_names(self):
        fill(self.source, IN_PATH_ORDER)
        with contextlib.chdir(self.source):
            self.source, self.target = Path("."), Path("../../relative")
            self.assertEqual(self.copy(), installed(IN_PATH_ORDER))


class ListingTest(FrameworkFilesTestCase):
    def setUp(self):
        super().setUp()
        self.framework = self.target / ".ravdo"

    def listed(self, root: Path | None = None) -> list[str]:
        return list(lock.managed_files(root or self.target))

    def test_every_file_is_listed_in_path_order_with_its_digest(self):
        fill(self.framework, IN_PATH_ORDER)
        expected = [(f".ravdo/{name}", sha256(f"{name}\n")) for name in IN_PATH_ORDER]
        self.assertEqual(list(lock.managed_files(self.target).items()), expected)

    def test_the_projects_own_files_and_caches_are_not_listed(self):
        own = [lock.PATH, lock.LOCAL_PRICES, *lock.UNPACKING]
        fill(self.target, [*own, "README.md", ".ravdo-plugins/ravdo-x"])
        fill(self.framework, ["docs/lock.json", *LOOKALIKES, *CACHES])
        expected = sorted([*LOOKALIKES, "docs/lock.json"])
        self.assertEqual(self.listed(), installed(expected))

    def test_a_link_to_a_file_is_listed_with_the_digest_of_that_file(self):
        fill(self.framework, ["VERSION"])
        (self.framework / "note.md").symlink_to(self.outside / "note.md")
        (self.framework / "linked").symlink_to(self.outside, target_is_directory=True)
        (self.framework / "broken").symlink_to(self.outside / "missing")
        self.assertEqual(
            lock.managed_files(self.target),
            {".ravdo/VERSION": sha256("VERSION\n"), ".ravdo/note.md": sha256(PLAIN)},
        )

    def test_a_linked_framework_folder_is_listed(self):
        fill(self.outside, ["docs/guide.md"])
        self.target.mkdir()
        self.framework.symlink_to(self.outside, target_is_directory=True)
        self.assertEqual(self.listed(), installed(["docs/guide.md", "note.md"]))

    def test_a_relative_root_gives_the_same_names(self):
        fill(self.framework, IN_PATH_ORDER)
        with contextlib.chdir(self.target):
            self.assertEqual(self.listed(Path(".")), installed(IN_PATH_ORDER))
        with contextlib.chdir(self.base):
            relative = Path(os.path.relpath(self.target, self.base))
            self.assertEqual(self.listed(relative), installed(IN_PATH_ORDER))

    def test_a_project_without_a_framework_has_no_managed_files(self):
        self.target.mkdir()
        self.assertEqual(lock.managed_files(self.target), {})


if __name__ == "__main__":
    unittest.main()
