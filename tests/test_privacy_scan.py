"""The privacy scan's API-key pattern ignores "sk-" inside a word ("task-create")."""

import contextlib
import io
import os
import subprocess
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401
from ravdo import config, dispatch, privacy_scan  # noqa: E402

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

    def scan(self, line: str) -> int:
        with contextlib.redirect_stdout(io.StringIO()):
            return privacy_scan.main(self.repo("a.txt", line + "\n"))

    def report(self, name: str, text: str) -> str:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(privacy_scan.main(self.repo(name, text)), 1)
        return out.getvalue()

    def test_an_email_finding_names_the_line_and_the_setting_but_not_the_address(self):
        author = "Someone <someone@corp.test>"  # privacy-ok
        out = self.report("package.json", f'{{\n  "name": "demo",\n  "author": "{author}"\n}}\n')
        finding = next(ln for ln in out.splitlines() if ln.startswith("package.json:3:"))
        self.assertIn('allow_emails = ["<address or @domain>"]', finding)
        self.assertIn("[privacy]", finding)
        self.assertIn("ravdo.toml", finding)
        self.assertNotIn("corp.test", out)

    def test_only_an_email_finding_suggests_allow_emails(self):
        key = f"sk-{TAIL}\n"
        self.assertNotIn("allow_emails", self.report("a.txt", key))
        out = self.report("a.txt", key + "someone@corp.test\n")  # privacy-ok
        self.assertNotIn("allow_emails", out.splitlines()[0])
        self.assertEqual(out.count("allow_emails"), 1)

    def test_a_credential_in_a_url_is_reported_without_suggesting_allow_emails(self):
        secret = "hunter2" * 2
        for userinfo in (f"app:{secret}", secret, f"app:x!{secret}"):
            with self.subTest(userinfo=userinfo):
                url = f"postgres://{userinfo}@db.corp.test/x"
                out = self.report("a.txt", f"someone@corp.test {url}\n")  # privacy-ok
                self.assertIn("a.txt:1: possible email address", out)
                self.assertNotIn("allow_emails", out)
                self.assertNotIn(secret, out)

    def test_an_address_in_a_url_query_still_gets_the_hint(self):
        out = self.report("a.txt", "https://host.test?to=someone@corp.test\n")  # privacy-ok
        self.assertIn("allow_emails", out)

    def test_the_scan_command_honors_allow_emails_whatever_its_case(self):
        root = self.repo("a.txt", "Someone@Corp.Test\n")  # privacy-ok
        (root / "ravdo.toml").write_text('[privacy]\nallow_emails = ["@CORP.test"]\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(dispatch.BUILTINS["scan"].run(config.load(root), []), 0)

    def test_a_committed_code_file_with_an_accented_name_fails_the_scan_command(self):
        # RV-394: git quotes such a name unless -z; macOS git prints an NFD name as NFC.
        for name in ("café", "café"):  # composed and decomposed
            with self.subTest(name=ascii(name)):
                root = self.repo("ravdo.toml", "")
                (root / "src").mkdir()
                (root / f"src/{name}.py").write_text(f'KEY = "sk-{TAIL}"\n', encoding="utf-8")
                ident = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
                subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
                subprocess.run(["git", "-C", str(root), *ident, "commit", "-qm", "add"], check=True)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    rc = dispatch.BUILTINS["scan"].run(config.load(root), [])
                shown = unicodedata.normalize("NFC", out.getvalue())
                self.assertEqual(rc, 1, shown)
                self.assertIn("src/café.py:1: possible API key", shown)
                self.assertNotIn(TAIL, shown)

    def test_an_ssh_git_remote_is_not_an_email(self):
        for line in (
            "url = git@github.com:owner/repo.git",
            'url.start_with?("git@github.com:")',
            "url.delete_prefix('git@host.test:')",
            "git@github.com:owner/one.git git@host.test:group/sub/two",
            "ssh://git@github.com/owner/repo.git",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.scan(line), 0)

    def test_an_address_that_is_not_an_ssh_git_remote_is_still_reported(self):
        for line in (
            "git@corp.test",  # privacy-ok
            "write to git@corp.test: today",  # privacy-ok
            "git@corp.test:22",  # privacy-ok
            "me@corp.test:owner/repo.git",  # privacy-ok
            "legit@corp.test:owner/repo.git",  # privacy-ok
            "git@github.com:owner/repo.git me@corp.test",  # privacy-ok
            "a@example.com me@corp.test",  # privacy-ok
            "ssh://git@github.com/owner/repo.git me@corp.test",  # privacy-ok
            "git@corp.test/owner/repo.git",  # privacy-ok
            "https://git@corp.test/owner/repo.git",  # privacy-ok
        ):
            with self.subTest(line=line):
                self.assertEqual(self.scan(line), 1)

    def test_a_placeholder_home_path_does_not_hide_a_later_one(self):
        for line in (
            "/home/user/a /home/zed/b",  # privacy-ok
            "PATH=/home/example/bin:/home/zed/bin",  # privacy-ok
            "/home/user/a /home/example/b /Users/zed/c",  # privacy-ok
            r"/home/user/a C:\Users\zed",  # privacy-ok
        ):
            with self.subTest(line=line):
                self.assertEqual(self.scan(line), 1)

    def test_a_line_with_only_placeholder_home_paths_is_clean(self):
        self.assertEqual(self.scan("/home/user/a:/home/example/b /home/user/c"), 0)

    def test_a_linux_home_directory_at_end_of_line_is_reported(self):
        for username in ("zed", "user2", "example_extra"):
            for prefix in ("", "/home/user/a "):
                with self.subTest(username=username, prefix=prefix):
                    self.assertEqual(self.scan(prefix + "/home/" + username), 1)

    def test_bare_placeholder_home_directories_are_clean(self):
        for username in ("user", "example"):
            with self.subTest(username=username):
                self.assertEqual(self.scan("/home/" + username), 0)

    def test_lock_source_line_may_carry_an_ssh_user_but_nothing_else_in_the_lock(self):
        root = self.repo("lock.json", "")
        (root / ".ravdo").mkdir()
        (root / "lock.json").unlink()
        text = '{\n  "source": "ci@host.test:o/r.git",\n  "x": "me@corp.test"\n}\n'  # privacy-ok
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


class TestWorkflowRepository(unittest.TestCase):
    """RV-376: with a separate workflow repository (ADR-0009) its files are scanned too."""

    def setUp(self):
        self.home = support.mkdtemp()
        self.code, self.workflow = self.home / "code", self.home / "workflow"
        for root in (self.code, self.workflow):
            subprocess.run(["git", "init", "-q", str(root)], check=True)
        self.write(self.code, "src/a.txt", "fine\n")
        self.write(self.workflow, "backlog/b.md", "fine\n")

    def write(self, root: Path, rel: str, text: str) -> None:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")

    def scan(self, rc: int, linked: bool = True, **privacy) -> str:
        cfg = config.Config(self.code, {"privacy": privacy}, self.workflow if linked else None)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(privacy_scan.from_config(cfg), rc, out.getvalue())
        return out.getvalue()

    def test_a_finding_names_the_folder_and_the_file_but_not_the_text(self):
        self.assertEqual(self.scan(0), "privacy scan: clean\n")
        self.write(self.workflow, "backlog/b.md", f"one\nsk-{TAIL}\n")
        out = self.scan(1)
        self.assertIn(f"{self.workflow}/backlog/b.md:2: possible API key", out)
        self.assertNotIn(TAIL, out)
        self.assertNotIn("clean", out)
        self.write(self.code, "src/a.txt", f"sk-{TAIL}\n")
        out = self.scan(1)
        self.assertTrue(out.startswith("src/a.txt:1: possible"), out)
        self.assertIn("2 possible sensitive item(s)", out)

    def test_the_privacy_settings_count_from_each_root(self):
        self.write(self.code, "vendor/a.txt", f"sk-{TAIL}\n")
        self.write(self.workflow, "vendor/a.txt", f"sk-{TAIL}\n")
        self.write(self.workflow, "backlog/b.md", "someone@corp.test\n")  # privacy-ok
        self.scan(0, skip_prefixes=["vendor/"], allow_emails=["@CORP.test"])
        self.write(self.workflow, "backlog/vendor/a.txt", f"sk-{TAIL}\n")
        out = self.scan(1, skip_prefixes=["vendor/"], allow_emails=["@CORP.test"])
        self.assertIn("1 possible", out)

    def test_a_non_ascii_name_and_a_git_hooks_environment_hide_nothing(self):
        self.write(self.workflow, "backlog/caf\u00e9.md", f"sk-{TAIL}\n")
        self.assertIn("caf\u00e9.md:1:", self.scan(1))
        git_dir = str(self.code / ".git")
        with mock.patch.dict(os.environ, GIT_DIR=git_dir, GIT_INDEX_FILE=f"{git_dir}/index"):
            self.assertIn("caf\u00e9.md:1:", self.scan(1))

    def test_a_folder_that_cannot_be_listed_fails_and_the_code_is_still_scanned(self):
        self.write(self.code, "src/a.txt", f"sk-{TAIL}\n")
        outer, plain = self.home / "outer", self.home / "plain"
        subprocess.run(["git", "init", "-q", str(outer)], check=True)
        self.write(outer, ".gitignore", "/inner/\n")
        self.write(outer, "inner/b.md", f"sk-{TAIL}\n")  # ignored there: git would list nothing
        plain.mkdir()
        for folder in (self.home / "absent", plain, outer / "inner"):
            with self.subTest(folder=folder.name):
                self.workflow = folder
                out = self.scan(1)
                self.assertIn(f"cannot scan the workflow folder {folder}", out)
                self.assertIn("src/a.txt:1:", out)
                self.assertNotIn("clean", out)

    def test_without_a_link_the_same_files_are_read(self):
        self.write(self.code, ".gitignore", "ignored.txt\n")
        for rel in ("ignored.txt", "logo.png", "vendor/x.txt", "lib/privacy_scan.py", "new.txt"):
            self.write(self.code, rel, "x\n")
        subprocess.run(["git", "-C", str(self.code), "add", "src/a.txt"], check=True)
        self.write(self.workflow, "backlog/b.md", f"sk-{TAIL}\n")
        listed = privacy_scan.files(self.code, ("vendor/",))
        self.assertEqual(sorted(listed), [".gitignore", "new.txt", "src/a.txt"])
        self.assertEqual(self.scan(0, linked=False), "privacy scan: clean\n")


if __name__ == "__main__":
    unittest.main()
