"""CDR-0005: the lock records a cleaned network origin URL, never credentials or paths."""

import os
import subprocess
import unittest

import support
from ravdo import lock

CLEAN = [
    ("https://example.com/org/repo.git", "https://example.com/org/repo.git"),
    ("https://user:tok3n@example.com/org/repo.git", "https://example.com/org/repo.git"),
    ("https://tok3n@example.com:8443/org/repo", "https://example.com:8443/org/repo"),
    ("https://example.com/org/repo.git?x=1#frag", "https://example.com/org/repo.git"),
    ("ssh://git@example.com/org/repo.git", "ssh://git@example.com/org/repo.git"),
    ("git@example.com:org/repo.git", "git@example.com:org/repo.git"),
    ("example.com:org/repo.git", ""),  # no user: not scp-style per CDR
]
LOCAL = [
    "file:///srv/git/repo.git",
    "/srv/git/repo.git",
    "../repo",
    "./repo",
    "C:\\repos\\repo",
    "",
    "   ",
    "https://",
    "https:///nohost",
    "http://example.com/repo.git",
    "ftp://example.com/repo.git",
    "git@:repo",
    "not a url",
]


class CleanOriginTest(unittest.TestCase):
    def test_network_urls_are_cleaned(self):
        for raw, want in CLEAN:
            with self.subTest(raw=raw):
                self.assertEqual(lock.clean_origin(raw), want or lock.LOCAL)

    def test_everything_else_is_local(self):
        for raw in LOCAL:
            with self.subTest(raw=raw):
                self.assertEqual(lock.clean_origin(raw), lock.LOCAL)


class OriginSourceTest(unittest.TestCase):
    def repo(self, remote=None):
        path = support.mkdtemp(prefix="ravdo-origin-")
        subprocess.run(["git", "init", "-q", str(path)], check=True)
        if remote:
            subprocess.run(["git", "-C", str(path), "remote", "add", "origin", remote], check=True)
        return path

    def test_origin_is_read_and_cleaned(self):
        repo = self.repo("https://u:secret@example.com/org/repo.git")
        self.assertEqual(lock.origin_source(repo), "https://example.com/org/repo.git")

    def test_no_origin_or_not_git_is_local(self):
        self.assertEqual(lock.origin_source(self.repo()), lock.LOCAL)
        self.assertEqual(lock.origin_source(support.mkdtemp(prefix="ravdo-nogit-")), lock.LOCAL)

    def test_file_origin_is_local(self):
        self.assertEqual(lock.origin_source(self.repo("file:///srv/x.git")), lock.LOCAL)


class SourceCommitTest(unittest.TestCase):
    def test_reading_the_checkout_leaves_its_index_alone(self):
        """A stopped init kills this git; one that writes the index would leave index.lock."""
        repo = support.mkdtemp(prefix="ravdo-source-")

        def git(*args):
            identity = ["-c", "user.name=t", "-c", "user.email=test@example.com"]
            subprocess.run(["git", "-C", str(repo), *identity, *args], check=True)

        git("init", "-q")
        (repo / "file").write_text("x\n")
        git("add", "file")
        git("commit", "-q", "-m", "First")
        os.utime(repo / "file", (0, 0))  # stale stat data: a plain `git status` rewrites the index
        before = (repo / ".git" / "index").read_bytes()
        self.assertRegex(lock.source_commit(repo, ("file",)), r"^[0-9a-f]{40}$")
        self.assertEqual((repo / ".git" / "index").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
