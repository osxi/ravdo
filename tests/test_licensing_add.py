"""`ravdo licensing add`: the files it writes pass the check, and a refusal writes nothing."""

import contextlib
import hashlib
import io
import os
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import support
from ravdo import config, dispatch, licensing

BODY = b"synthetic third-party file\n"
STATED = ["--license", "MIT", "--source", "https://example.com/lib", "--author", "Example Author"]
REGISTRY = "licenses/registry.toml"


def project(files: tuple[str, ...] = ("third_party/lib.txt",)) -> Path:
    root = support.mkdtemp()
    (root / "ravdo.toml").write_text("[licensing]\ncheck = true\n")
    for rel in files:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(BODY)
    return root


def add(root: Path, *args: str, cwd: str = ".") -> tuple[int, str]:
    before = os.getcwd()
    os.chdir(root / cwd)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(out):
            rc = dispatch.dispatch("licensing", ["add", *args], config.load(root))
    finally:
        os.chdir(before)
    return rc, out.getvalue()


def check(root: Path) -> list[str]:
    return licensing.problems(root, config.load(root).get("licensing"))


def state(root: Path) -> tuple:
    return tuple(
        (root / name).read_bytes() if (root / name).is_file() else None
        for name in (REGISTRY, "CREDITS.md")
    )


def entries(root: Path) -> list[dict]:
    return tomllib.loads((root / REGISTRY).read_text(encoding="utf-8"))["file"]


class AddTest(unittest.TestCase):
    def test_adding_a_file_makes_the_check_pass(self):
        root = project()
        self.assertTrue(check(root))
        rc, out = add(root, "third_party/lib.txt", *STATED)
        self.assertEqual(rc, 0, out)
        self.assertEqual(check(root), [])
        entry = entries(root)[0]
        self.assertEqual(entry["hash"], hashlib.sha256(BODY).hexdigest())
        self.assertEqual(entry["modification"], "none")
        self.assertIn(
            "- third_party/lib.txt: Example Author, MIT\n", (root / "CREDITS.md").read_text()
        )

    def test_a_path_is_read_from_the_current_folder(self):
        root = project()
        self.assertEqual(add(root, "lib.txt", *STATED, cwd="third_party")[0], 0)
        self.assertEqual(entries(root)[0]["path"], "third_party/lib.txt")

    def test_running_twice_adds_nothing(self):
        root = project()
        add(root, "third_party/lib.txt", *STATED, "--date", "2026-01-02")
        first = state(root)
        rc, out = add(root, "third_party/lib.txt", *STATED[2:], "--license", "mit")
        self.assertEqual(rc, 0, out)
        self.assertEqual(state(root), first)

    def test_quotes_and_backslashes_survive(self):
        root = project()
        author = 'Example "Q" \\ Author'
        add(root, "third_party/lib.txt", *STATED[:4], "--author", author)
        self.assertEqual(entries(root)[0]["author"], author)
        self.assertEqual(check(root), [])

    def test_a_second_file_keeps_the_first_and_its_comments(self):
        root = project(("third_party/lib.txt.map", "third_party/lib.txt"))
        add(root, "third_party/lib.txt.map", *STATED)
        registry = root / REGISTRY
        registry.write_text("# kept\n" + registry.read_text().rstrip("\n"))
        rc, out = add(root, "third_party/lib.txt", *STATED)
        self.assertEqual(rc, 0, out)
        self.assertEqual(check(root), [])
        self.assertIn("# kept", registry.read_text())
        self.assertIn("- third_party/lib.txt: ", (root / "CREDITS.md").read_text())

    def test_a_missing_credits_line_is_restored(self):
        root = project()
        add(root, "third_party/lib.txt", *STATED)
        (root / "CREDITS.md").write_text("# Credits")
        self.assertEqual(add(root, "third_party/lib.txt", *STATED)[0], 0)
        self.assertEqual(check(root), [])
        self.assertEqual(len(entries(root)), 1)

    def test_missing_fields_of_a_matching_entry_are_filled_in(self):
        root = project()
        add(root, "third_party/lib.txt", *STATED)
        registry = root / REGISTRY
        kept = [
            line
            for line in registry.read_text().splitlines(keepends=True)
            if not line.startswith(("date", "modification"))
        ]
        registry.write_text("".join(kept))
        rc, out = add(root, "third_party/lib.txt", *STATED)
        self.assertEqual(rc, 0, out)
        self.assertEqual(check(root), [])
        self.assertEqual(len(entries(root)), 1)
        first = state(root)
        add(root, "third_party/lib.txt", *STATED)
        self.assertEqual(state(root), first)

    def test_update_replaces_one_entry_and_its_credits_line(self):
        root = project(("third_party/lib.txt", "third_party/other.txt"))
        add(root, "third_party/lib.txt", *STATED, "--date", "2026-01-02", "--modification", "cut")
        add(root, "third_party/other.txt", *STATED)
        registry = root / REGISTRY
        registry.write_text(
            registry.read_text().replace("[[file]]\n", '# mine\n[[file]]\nnote = "keep"\n', 1)
        )
        (root / "third_party/lib.txt").write_bytes(b"changed\n")
        rc, out = add(
            root, "third_party/lib.txt", *STATED[2:], "--license", "Apache-2.0", "--update"
        )
        self.assertEqual(rc, 0, out)
        self.assertEqual(check(root), [])
        first, second = entries(root)
        self.assertEqual(
            (first["license"], first["date"], first["modification"], first["note"]),
            ("Apache-2.0", "2026-01-02", "cut", "keep"),
        )
        self.assertEqual(second["license"], "MIT")
        self.assertIn("# mine", registry.read_text())
        credits = (root / "CREDITS.md").read_text()
        self.assertEqual(credits.count("- third_party/lib.txt:"), 1)
        self.assertIn("- third_party/lib.txt: Example Author, Apache-2.0\n", credits)


class RefusalTest(unittest.TestCase):
    def refused(self, root: Path, *args: str, says: str) -> None:
        before = state(root)
        rc, out = add(root, *args)
        self.assertNotEqual(rc, 0, out)
        self.assertIn(says, out)
        self.assertEqual(state(root), before)

    def test_license_source_and_author_are_never_guessed(self):
        root = project()
        for i, flag in enumerate(("--license", "--source", "--author")):
            rest = STATED[: 2 * i] + STATED[2 * i + 2 :]
            self.refused(root, "third_party/lib.txt", *rest, says=flag)
            self.refused(root, "third_party/lib.txt", *rest, flag, " ", says=flag)

    def test_an_unknown_license(self):
        self.refused(
            project(),
            "third_party/lib.txt",
            *STATED[2:],
            "--license",
            "GPL-3.0-only",
            says="not on the allowlist",
        )

    def test_a_value_with_a_line_break(self):
        self.refused(
            project(),
            "third_party/lib.txt",
            *STATED[:4],
            "--author",
            "A\n- x: B",
            says="--author",
        )

    def test_a_changed_file_or_statement_needs_update(self):
        root = project()
        add(root, "third_party/lib.txt", *STATED)
        self.refused(root, "third_party/lib.txt", *STATED[:4], "--author", "Other", says="--update")
        (root / "third_party/lib.txt").write_bytes(b"changed\n")
        self.refused(root, "third_party/lib.txt", *STATED, says="--update")

    def test_a_path_outside_the_project(self):
        root = project()
        outside = support.mkdtemp() / "lib.txt"
        outside.write_bytes(BODY)
        self.refused(root, str(outside), *STATED, says="outside the project")
        (root / "third_party/link.txt").symlink_to(outside)
        self.refused(root, "third_party/link.txt", *STATED, says="outside the project")
        (root / "third_party/dir").symlink_to(outside.parent)
        self.refused(root, "third_party/dir/lib.txt", *STATED, says="outside the project")

    def test_a_missing_file_or_a_folder(self):
        root = project()
        self.refused(root, "third_party/none.txt", *STATED, says="not a file")
        self.refused(root, "third_party", *STATED, says="not a file")

    def test_the_credits_file_itself(self):
        root = project()
        (root / "CREDITS.md").write_text("# Credits\n")
        self.refused(root, "CREDITS.md", *STATED, says="CREDITS.md")

    def test_a_registry_that_cannot_be_read_or_extended(self):
        for data in (b"[[file]\n", b"file = []\n", b"\xff"):
            root = project()
            (root / "licenses").mkdir()
            (root / REGISTRY).write_bytes(data)
            self.refused(root, "third_party/lib.txt", *STATED, says="registry")

    def test_a_failed_credits_write_leaves_the_registry_unchanged(self):
        real = os.replace

        def fail_on_credits(src, dst):
            if Path(dst).name == "CREDITS.md":
                raise OSError("synthetic")
            real(src, dst)

        for registered in (False, True):
            root = project(("third_party/lib.txt", "third_party/other.txt"))
            if registered:
                add(root, "third_party/other.txt", *STATED)
            with mock.patch("os.replace", fail_on_credits):
                self.refused(root, "third_party/lib.txt", *STATED, says="cannot write")
            self.assertEqual((root / "licenses").exists(), registered)
            self.assertEqual(list(root.rglob("*.ravdo-tmp")), [])

    def test_usage(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            rc = dispatch.dispatch("licensing", [], config.load(project()))
        self.assertEqual(rc, 2)
        self.assertIn("usage: ravdo licensing add", err.getvalue())


if __name__ == "__main__":
    unittest.main()
