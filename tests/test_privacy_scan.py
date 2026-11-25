"""The privacy scan's API-key pattern ignores "sk-" inside a word ("task-create")."""

import contextlib
import io
import subprocess
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import privacy_scan  # noqa: E402

KEY = privacy_scan.PATTERNS["API key (sk-)"]
TAIL = "a" * 30  # built here so this file does not trip the scan itself


class TestApiKeyPattern(unittest.TestCase):
    def test_a_key_on_its_own_matches(self):
        self.assertIsNotNone(KEY.search(f"token: sk-{TAIL}"))
        self.assertIsNotNone(KEY.search(f'"sk-{TAIL}"'))

    def test_sk_inside_a_word_does_not_match(self):
        self.assertIsNone(KEY.search(f"cir/0116-rv-207-task-create-{TAIL}.md"))


class TestScan(unittest.TestCase):
    def repo(self, name: str, text: str) -> Path:
        root = support.mkdtemp()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        (root / name).write_text(text, encoding="utf-8")
        return root

    def test_flags_an_email_and_a_home_path_but_honors_the_allowances(self):
        root = self.repo("a.txt", "mail me at someone@corp.test or see /home/zed/x\n")  # privacy-ok
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(privacy_scan.main(root), 1)
        self.assertIn("email address", out.getvalue())
        self.assertIn("home path", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(
                privacy_scan.main(root, allow_emails=("@corp.test",)), 1
            )  # path remains
        ok = self.repo(
            "b.txt", "a@example.com /home/user/x  # fine\nsomeone@corp.test  # privacy-ok\n"
        )
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(privacy_scan.main(ok), 0)

    def test_lock_source_line_may_carry_an_ssh_user_but_nothing_else_in_the_lock(self):
        root = self.repo("lock.json", "")
        (root / ".ravdo").mkdir()
        (root / "lock.json").unlink()
        text = (
            '{\n  "source": "git@host.test:org/repo.git",\n  "x": "me@corp.test"\n}\n'  # privacy-ok
        )
        (root / ".ravdo/lock.json").write_text(text, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(privacy_scan.main(root), 1)
        self.assertIn("lock.json:3:", out.getvalue())
        self.assertNotIn("lock.json:2:", out.getvalue())

    def test_skip_prefixes(self):
        root = support.mkdtemp()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        (root / "vendor").mkdir()
        (root / "vendor/a.txt").write_text("x@corp.test\n")  # privacy-ok
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(privacy_scan.main(root, ("vendor/",)), 0)


if __name__ == "__main__":
    unittest.main()
