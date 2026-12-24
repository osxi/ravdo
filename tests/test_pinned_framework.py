"""The pinned framework of a project with a separate workflow repository (ADR-0009 point 8, RV-374).

The fast tests run the real entry file with a small made-up release, served by git from a local
folder. The ones with the real framework (`external`, `internal`, `upgrade`, `worker prepare`)
use the working tree, committed as a release, and are mostly `support.slow`. Nothing here uses the
network or the user's own cache.
"""

import ast
import base64
import json
import os
import shutil
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import support
import test_workflow_switch as switch
from ravdo import pinned

entry = pinned.entry
ENTRY = support.REPO / "framework" / "ravdo"
TRACKED = [".ravdo/.gitignore", ".ravdo/pin.json", ".ravdo/ravdo"]
LOGIN = ("synthetic", "not-a-real-password")
CLI = """import sys
from pathlib import Path


def main():
    print((Path(__file__).resolve().parents[2] / "VERSION").read_text().strip(), *sys.argv[1:])
    return 0
"""


def small_release(at: Path) -> None:
    """A repository with two tagged releases of a made-up framework around the real entry file."""
    at.mkdir(parents=True)
    env = switch.environment(at.parent)
    switch.git(at, "init", "-q", "-b", "main", env=env)
    for version in ("1.0.0", "1.1.0"):
        shutil.rmtree(at / "framework", ignore_errors=True)
        switch.write(at, "framework/ravdo", ENTRY.read_text(), 0o755)
        switch.write(at, "framework/VERSION", version + "\n")
        switch.write(at, "framework/lib/ravdo/__init__.py", "")
        switch.write(at, "framework/lib/ravdo/cli.py", CLI)
        switch.write(at, "framework/docs/guide.md", f"# Guide for {version}\n")
        switch.write(at, f"framework/docs/only-{version}.md", "x\n")
        switch.write(at, "framework/presets/tool", "#!/bin/sh\necho tool\n", 0o755)
        switch.git(at, "add", "-A", env=env)
        switch.git(at, "commit", "-qm", version, env=env)
        switch.git(at, "tag", f"v{version}", env=env)


def serve(case: unittest.TestCase, folder: Path, env: dict) -> str:
    """The address of `folder`/ravdo.git on a local git server that asks for LOGIN."""
    backend = subprocess.run(
        ["git", "--exec-path"], capture_output=True, text=True, check=True
    ).stdout.strip()
    wanted = "Basic " + base64.b64encode(":".join(LOGIN).encode()).decode()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def answer(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            if self.headers.get("Authorization") != wanted:
                self.send_response(401)
                self.send_header("WWW-Authenticate", 'Basic realm="ravdo"')
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            path, _, query = self.path.partition("?")
            done = subprocess.run(
                [f"{backend}/git-http-backend"],
                input=body,
                capture_output=True,
                env={
                    **env,
                    "GIT_PROJECT_ROOT": str(folder),
                    "GIT_HTTP_EXPORT_ALL": "1",
                    "GIT_PROTOCOL": self.headers.get("Git-Protocol", ""),
                    "PATH_INFO": path,
                    "QUERY_STRING": query,
                    "REQUEST_METHOD": self.command,
                    "CONTENT_TYPE": self.headers.get("Content-Type", ""),
                    "HTTP_CONTENT_ENCODING": self.headers.get("Content-Encoding", ""),
                },
            )
            head, _, content = done.stdout.partition(b"\r\n\r\n")
            fields = dict(line.split(": ", 1) for line in head.decode().split("\r\n"))
            self.send_response(int(fields.pop("Status", "200").split()[0]))
            for name, value in fields.items():
                self.send_header(name, value)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        do_GET = do_POST = answer

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    case.addCleanup(server.server_close)
    case.addCleanup(server.shutdown)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}/ravdo.git"


class LauncherTest(unittest.TestCase):
    """AC 1 to 4 on the entry file itself."""

    def setUp(self):
        self.home = support.mkdtemp() / "p"
        self.home.mkdir()
        self.source = self.home / "source"
        shutil.copytree(support.template(("small",), lambda at: small_release(at)), self.source)
        self.cache = self.home / "cache"
        self.env = {
            **switch.environment(self.home),
            "RAVDO_CACHE": str(self.cache),
            "RAVDO_SOURCE": str(self.source),
        }
        self.code = self.home / "code"
        self.code.mkdir()
        self.git("init", "-q", "-b", "main")
        self.pin("1.0.0")

    def git(self, *args: str, cwd: Path | None = None) -> str:
        return switch.git(cwd or self.code, *args, env=self.env)

    def pin(self, version: str, **over) -> None:
        """Commit the three tracked files for `version`."""
        self.git("checkout", "-q", f"v{version}", cwd=self.source)
        digest = entry.checksum(entry.entries(self.source / "framework"))
        pin = {"version": version, "sha256": digest, **over}
        switch.write(self.code, ".ravdo/pin.json", json.dumps(pin))
        switch.write(self.code, ".ravdo/.gitignore", pinned.IGNORE_TEXT)
        switch.write(self.code, ".ravdo/ravdo", ENTRY.read_text(), 0o755)
        self.git("add", *TRACKED)
        self.git("commit", "-qm", f"pin {version}")

    def run_it(self, cwd: Path | None = None, **env) -> subprocess.CompletedProcess:
        merged = {k: v for k, v in {**self.env, **env}.items() if v is not None}
        return subprocess.run(
            [sys.executable, ".ravdo/ravdo", "hello"],
            cwd=cwd or self.code,
            env=merged,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=60,
        )

    def runs(self, says: str = "1.0.0 hello\n", **kw) -> str:
        done = self.run_it(**kw)
        self.assertEqual((done.returncode, done.stdout), (0, says), done.stderr)
        return done.stderr

    def refuses(self, *says: str, **kw) -> str:
        done = self.run_it(**kw)
        self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
        for text in says:
            self.assertIn(text, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        return done.stderr

    def no_source(self) -> None:
        shutil.rmtree(self.source)

    def test_a_first_run_unpacks_and_git_sees_only_three_files(self):
        self.assertIn("fetching v1.0.0", self.runs())
        self.assertEqual(self.git("ls-files", ".ravdo").split(), TRACKED)
        self.assertEqual(self.git("status", "--porcelain", "-uall"), "")
        self.assertTrue(os.access(self.code / ".ravdo/presets/tool", os.X_OK))
        self.assertEqual(self.runs(), "")

    def test_the_network_is_needed_once_for_every_worktree_and_clone(self):
        self.runs()
        self.no_source()
        self.git("worktree", "add", "-q", "--detach", str(self.home / "tree"))
        self.git("clone", "-q", str(self.code), str(self.home / "clone"))
        for name in ("tree", "clone"):
            self.assertEqual(self.runs(cwd=self.home / name), "")
            self.assertTrue((self.home / name / ".ravdo/docs/guide.md").is_file())

    def test_a_read_only_cache_is_enough(self):  # a sandboxed worker's view of it
        self.runs()
        self.no_source()
        self.git("worktree", "add", "-q", "--detach", str(self.home / "tree"))
        folders = [self.cache, *(p for p in self.cache.rglob("*") if p.is_dir())]
        for folder in folders:
            folder.chmod(0o555)
        self.addCleanup(lambda: [folder.chmod(0o755) for folder in folders])
        self.assertEqual(self.runs(cwd=self.home / "tree"), "")

    def test_a_release_that_does_not_match_the_pin_never_runs(self):
        self.pin("1.0.0", sha256="0" * 64)
        err = self.refuses("does not match the checksum", "0" * 64, "nothing ran")
        self.assertIn(str(self.source), err)
        self.assertFalse((self.code / ".ravdo/lib").exists())
        self.assertFalse(self.cache.exists())

    def test_a_damaged_cache_is_not_used(self):
        self.runs()
        (cached,) = self.cache.iterdir()
        (cached / "lib/ravdo/cli.py").write_text("raise SystemExit('bad')\n")
        self.git("worktree", "add", "-q", "--detach", str(self.home / "tree"))
        self.assertIn("fetching", self.runs(cwd=self.home / "tree"))  # and it is repaired
        self.no_source()
        self.git("worktree", "add", "-q", "--detach", str(self.home / "other"))
        self.assertEqual(self.runs(cwd=self.home / "other"), "")

    def test_a_changed_or_added_unpacked_file_never_runs(self):
        self.runs()
        cli = self.code / ".ravdo/lib/ravdo/cli.py"
        cli.write_text("print('changed')\n")
        self.refuses("lib/ravdo/cli.py", "unpacked.local.txt")
        cli.write_text(CLI)
        added = self.code / ".ravdo/lib/json.py"
        added.write_text("print('added')\n")
        self.refuses("lib/json.py")
        (self.code / ".ravdo/unpacked.local.txt").unlink()  # as the message says
        self.runs()
        self.assertFalse(added.exists())

    def test_a_forged_stamp_does_not_help(self):
        self.runs()
        folder = self.code / ".ravdo"
        (folder / "lib/ravdo/cli.py").write_text("print('changed')\n")
        text = entry.manifest(entry.entries(folder))
        (folder / "unpacked.local.txt").write_text(text)
        self.runs()

    def test_a_link_in_the_unpacked_files_is_not_written_through(self):
        self.runs()
        outside = self.home / "outside"
        shutil.move(self.code / ".ravdo/docs", outside)
        (outside / "guide.md").write_text("mine\n")
        (self.code / ".ravdo/docs").symlink_to(outside)
        self.refuses("docs")
        (self.code / ".ravdo/unpacked.local.txt").unlink()
        self.runs()
        self.assertEqual((outside / "guide.md").read_text(), "mine\n")
        self.assertFalse((self.code / ".ravdo/docs").is_symlink())

    def test_a_new_pin_replaces_the_files_and_keeps_local_prices(self):
        self.runs()
        switch.write(self.code, ".ravdo/data/telemetry_prices.local.json", "{}\n")
        self.pin("1.1.0")
        self.runs("1.1.0 hello\n")
        docs = sorted(p.name for p in (self.code / ".ravdo/docs").iterdir())
        self.assertEqual(docs, ["guide.md", "only-1.1.0.md"])
        self.assertTrue((self.code / ".ravdo/data/telemetry_prices.local.json").is_file())
        self.no_source()
        self.git("checkout", "-q", "HEAD~1")  # an older commit, from the cache
        self.assertEqual(self.runs(), "")

    def test_a_pin_can_name_a_commit_that_has_no_tag(self):
        commit = self.git("rev-parse", "v1.0.0", cwd=self.source).strip()
        self.pin("1.0.0", commit=commit)
        self.git("tag", "-d", "v1.0.0", cwd=self.source)
        self.assertIn(f"fetching v1.0.0 (commit {commit})", self.runs())

    def test_a_pin_with_a_commit_needs_a_named_source(self):
        commit = self.git("rev-parse", "v1.0.0", cwd=self.source).strip()
        self.pin("1.0.0", commit=commit)
        says = ("needs a source that you name", commit, f"git config ravdo.source {entry.PUBLIC}")
        self.refuses(*says, "RAVDO_SOURCE", RAVDO_SOURCE=None)
        self.assertFalse(self.cache.exists())
        self.assertFalse((self.code / ".ravdo/lib").exists())
        self.runs()
        tree = self.home / "tree"
        self.git("worktree", "add", "-q", "--detach", str(tree))
        self.refuses(*says, RAVDO_SOURCE=None, cwd=tree)  # in the cache
        self.assertFalse((tree / ".ravdo/lib").exists())
        self.refuses(*says, RAVDO_SOURCE=None)  # unpacked
        self.git("config", "ravdo.source", entry.PUBLIC)
        self.runs(RAVDO_SOURCE=None)
        self.runs(RAVDO_SOURCE=None, cwd=tree)

    def test_only_this_clones_own_git_config_names_a_source(self):
        self.in_process()
        del os.environ["RAVDO_SOURCE"]
        for project in (self.code, self.code / "sub"):
            for folder in (project, project / ".ravdo"):
                switch.write(folder, "HEAD", "ref: refs/heads/main\n")
                switch.write(folder, "config", "[core]\n\tbare = true\n[ravdo]\n\tsource = /x\n")
                switch.write(folder, "objects/x", "")
                switch.write(folder, "refs/x", "")
            self.assertEqual(entry.configured(project / ".ravdo"), "")
            self.assertEqual(entry.configured(project), "")

    def test_a_pin_with_a_commit_is_written_only_for_a_named_source(self):
        self.in_process()
        del os.environ["RAVDO_SOURCE"]
        commit = self.git("rev-parse", "v1.0.0", cwd=self.source).strip()
        self.git("tag", "-d", "v1.0.0", cwd=self.source)
        args = (self.code, self.source / "framework", "1.0.0", commit, str(self.source))
        with self.assertRaisesRegex(pinned.install.Refused, "a pin with a commit needs a source"):
            pinned.plan(*args)
        self.git("config", "ravdo.source", str(self.source))
        made = pinned.plan(*args)
        self.assertEqual((made.pin["commit"], made.setting), (commit, ""))
        for text in (commit, "RAVDO_SOURCE", f"git config ravdo.source {self.source}"):
            self.assertIn(text, made.note)

    def test_the_public_address_is_not_stored_for_the_user(self):
        made = {"version": "1.0.0", "sha256": "a" * 64}
        self.in_process()
        del os.environ["RAVDO_SOURCE"]
        with patch.object(pinned, "pin_for", return_value=made) as pin_for:
            for address in (
                "https://github.com/osxi/ravdo",
                "git@github.com:osxi/ravdo.git",
                "ssh://git@github.com/osxi/ravdo.git",
            ):
                plan = pinned.plan(self.code, self.source, "1.0.0", "", address)
                self.assertEqual((plan.setting, plan.note), ("", ""))
                self.assertEqual(pin_for.call_args.args[3], entry.PUBLIC)

    def test_a_printed_command_keeps_the_ssh_user_and_no_password(self):
        self.in_process()
        os.environ["RAVDO_SOURCE"] = "ssh://git:hunter2@git.example.invalid/r.git"  # privacy-ok
        made = {"version": "1.0.0", "sha256": "a" * 64, "commit": "b" * 40}
        with patch.object(pinned, "pin_for", return_value=made):
            note = pinned.plan(self.code, self.source, "1.0.0", "b" * 40, entry.PUBLIC).note
        address = "ssh://git@git.example.invalid/r.git"  # privacy-ok
        self.assertIn(f"git config ravdo.source {address}`", note)
        self.assertNotIn("hunter2", note)

    def test_the_guides_command_prints_the_checksum_of_a_release(self):
        guide = (support.REPO / "docs/guide.md").read_text()
        (command,) = [line for line in guide.splitlines() if "runpy" in line]
        shutil.copytree(self.source, self.home / "ravdo-release")
        switch.write(self.code, "hashlib.py", "raise SystemExit('a file of the project ran')\n")
        done = subprocess.run(command, shell=True, cwd=self.code, capture_output=True, text=True)
        pin = json.loads((self.code / ".ravdo/pin.json").read_text())
        self.assertEqual(done.stdout.strip(), pin["sha256"], done.stderr)

    def test_a_pin_is_checked_before_it_is_used(self):
        good = "a" * 64
        for bad in (
            {"version": "1.0.0", "sha256": good, "commit": ""},
            {"version": "1.0.0", "sha256": good, "commit": None},
            {"version": "1.0.0", "sha256": good, "commit": "a" * 39},
            {"version": "1.0.0", "sha256": good, "commit": good},  # git takes it for a name
            {"version": "1.0.\u0661", "sha256": good},
            {"version": "1.0.0-a..b", "sha256": good},
            {"version": "1.0.9999999999", "sha256": good},
            {"version": "../../x", "sha256": good},
            {"version": "1.0.0", "sha256": "../" + good},
            {"version": "1.0.0", "sha256": good, "commit": "--upload-pack=x"},
            {"version": "1.0.0", "sha256": good, "source": "x"},
            {"version": "1.0.0\n", "sha256": good},
            {"version": "1.0.0"},
            [],
        ):
            with self.subTest(bad):
                switch.write(self.code, ".ravdo/pin.json", json.dumps(bad))
                with self.assertRaisesRegex(entry.PinError, "not a valid pin"):
                    entry.read_pin(self.code / ".ravdo")
        self.refuses("not a valid pin")
        switch.write(self.code, ".ravdo/pin.json", "{")
        self.refuses("cannot read")

    def test_without_access_it_says_what_to_do(self):
        gone = "https://user:hunter2@localhost:1/ravdo.git"  # privacy-ok
        err = self.refuses("cannot get ravdo v1.0.0", "Git login", RAVDO_SOURCE=gone)
        self.assertIn("git config ravdo.source", err)
        self.assertIn("https://localhost:1/ravdo.git", err)
        self.assertNotIn("hunter2", err)

    def test_the_source_comes_from_the_environment_or_the_local_git_config(self):
        (self.home / "gitconfig").write_text(switch.GITCONFIG + "[ravdo]\n\tsource = /global\n")
        folder = self.code / ".ravdo"
        with patch.dict(os.environ, self.env, clear=True):
            self.assertEqual(entry.source(folder), str(self.source))
            del os.environ["RAVDO_SOURCE"]
            self.assertEqual(entry.source(folder), entry.PUBLIC)
            for value in ("git@example.invalid:x/ravdo.git", "ssh://h/x", "/srv/ravdo"):
                self.git("config", "ravdo.source", value)
                self.assertEqual(entry.source(folder), value)
            for value in ("../ravdo", "--upload-pack=x:y"):
                self.git("config", "ravdo.source", value)
                with self.assertRaisesRegex(entry.PinError, "not a URL or an absolute path"):
                    entry.source(folder)
        self.git("config", "ravdo.source", str(self.source))
        self.runs(RAVDO_SOURCE=None)

    def test_a_private_repository_over_http_uses_the_existing_login(self):
        self.git("clone", "-q", "--bare", str(self.source), str(self.home / "served/ravdo.git"))
        origin = serve(self, self.home / "served", self.env)
        err = self.refuses("cannot get ravdo v1.0.0", "Git login", RAVDO_SOURCE=origin)
        self.assertIn(origin, err)
        helper = f"!printf 'username={LOGIN[0]}\\npassword={LOGIN[1]}\\n'; :"
        self.git("config", "--global", "credential.helper", helper)
        self.runs(RAVDO_SOURCE=origin)

    def test_a_merge_conflict_in_the_pin_is_named_and_solved_by_its_command(self):
        self.git("checkout", "-q", "-b", "side")
        self.pin("1.1.0")
        self.git("checkout", "-q", "main")
        switch.write(self.code, ".ravdo/pin.json", '{"sha256": "' + "0" * 64 + '"}')
        self.git("commit", "-qam", "another pin")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "-q", "side")
        err = self.refuses("merge conflict", "MERGE_HEAD")
        self.assertNotIn("JSON", err)
        command = "git checkout MERGE_HEAD -- .ravdo/pin.json .ravdo/ravdo"
        self.assertIn(command, err)
        subprocess.run(command, shell=True, cwd=self.code, env=self.env, check=True)
        self.git("commit", "-qm", "merged")
        self.runs("1.1.0 hello\n")

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root writes anywhere")
    def test_a_read_only_checkout_that_is_unpacked_runs(self):
        self.runs()
        self.no_source()
        shutil.rmtree(self.cache)
        folders = [self.code, *(p for p in self.code.rglob("*") if p.is_dir())]
        for folder in folders:
            folder.chmod(0o555)
        self.addCleanup(lambda: [folder.chmod(0o755) for folder in folders])
        self.assertEqual(self.runs(), "")

    def test_unpacking_lets_git_replace_the_files_in_other_commits(self):
        exclude = self.code / ".git/info/exclude"
        exclude.write_bytes(b"/mine")  # no final newline
        self.git("worktree", "add", "-q", "--detach", str(self.home / "tree"))
        self.runs(cwd=self.home / "tree")
        self.runs()
        lines = exclude.read_text().splitlines()
        self.assertEqual((lines[0], lines.count("/.ravdo/*")), ("/mine", 1))
        sub = self.code / "a [b]/app"  # a project in a folder of its repository
        shutil.copytree(self.code / ".ravdo", sub / ".ravdo")
        shutil.rmtree(sub / ".ravdo/lib")
        self.runs(cwd=sub)
        self.assertIn(r"/a \[b]/app/.ravdo/*", exclude.read_text().splitlines())
        self.git("check-ignore", "-q", "a [b]/app/.ravdo/lib/ravdo/cli.py")

    def test_it_runs_inside_a_git_hook(self):
        self.runs(GIT_DIR=str(self.code / ".git"), GIT_INDEX_FILE=str(self.code / ".git/index"))

    def test_a_line_ending_setting_does_not_change_the_checksum(self):
        (self.home / "gitconfig").write_text(switch.GITCONFIG + "[core]\n\tautocrlf = true\n")
        self.runs()

    def test_two_first_runs_at_once(self):
        runs = [
            subprocess.Popen(
                [sys.executable, ".ravdo/ravdo"],
                cwd=self.code,
                env=self.env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for _ in range(3)
        ]
        for run in runs:
            out, err = run.communicate(timeout=60)
            self.assertEqual((run.returncode, out), (0, "1.0.0\n"), err)

    def cached(self) -> Path:
        (kept,) = (path for path in self.cache.iterdir() if len(path.name) == 64)
        return kept

    def big_release(self) -> None:
        """Make v1.0.0 as large as a real release, so that reading and copying it take a while."""
        self.git("checkout", "-q", "v1.0.0", cwd=self.source)
        for number in range(300):
            switch.write(self.source, f"framework/data/{number}.txt", f"{number}\n")
        self.git("add", "framework", cwd=self.source)
        self.git("commit", "-qm", "big", cwd=self.source)
        self.git("tag", "-f", "v1.0.0", cwd=self.source)
        self.pin("1.0.0")

    def clones_at_once(self, count: int = 8) -> None:
        """Start the first run of `count` separate clones together; every one must work."""
        clones = [self.home / f"clone-{number}" for number in range(count)]
        for clone in clones:
            self.git("clone", "-q", str(self.code), str(clone))
        runs = [
            subprocess.Popen(
                [sys.executable, ".ravdo/ravdo"],
                cwd=clone,
                env=self.env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            for clone in clones
        ]
        done = [(*run.communicate(timeout=60), run.returncode) for run in runs]
        self.assertEqual([d for d in done if (d[0], d[2]) != ("1.0.0\n", 0)], [])
        kept = self.cached()
        self.assertEqual(entry.checksum(entry.entries(kept)), kept.name)
        self.assertEqual(list(self.cache.glob("new-*")), [])

    def test_first_runs_of_several_clones_at_once(self):
        self.big_release()
        self.clones_at_once()

    @support.slow  # the in-process tests below cover the same steps
    def test_several_clones_find_one_damaged_entry(self):
        self.big_release()
        self.runs()
        (self.cached() / "lib/ravdo/cli.py").write_text("raise SystemExit('bad')\n")
        self.clones_at_once()

    def in_process(self) -> dict:
        """The pin, with this process using the test's cache and source."""
        patcher = patch.dict(os.environ, self.env, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        return entry.read_pin(self.code / ".ravdo")

    def test_an_entry_that_another_process_stored_meanwhile_stays(self):
        self.in_process()
        tree, copy, other = self.source / "framework", entry.copy, []

        def slow_copy(*args):
            if not other:
                other.append(None)  # the nested keep() copies too
                other.append(entry.keep(tree).stat().st_ino)
            copy(*args)

        with patch.object(entry, "copy", slow_copy):
            kept = entry.keep(tree)
        self.assertEqual(kept.stat().st_ino, other[1])

    def test_a_damaged_entry_that_another_process_replaced_meanwhile_stays(self):
        self.in_process()
        tree, locked, other = self.source / "framework", entry.locked, []
        (entry.keep(tree) / "VERSION").write_text("bad\n")

        def waiting(folder):
            if not other:
                other.append(None)  # the nested keep() takes the lock too
                other.append(entry.keep(tree).stat().st_ino)
            return locked(folder)

        with patch.object(entry, "locked", waiting):
            kept = entry.keep(tree)
        self.assertEqual(kept.stat().st_ino, other[1])

    def test_a_damaged_entry_of_any_kind_is_replaced(self):
        self.in_process()
        tree = self.source / "framework"
        kept = entry.keep(tree)
        for kind in ("changed", "empty", "file", "link"):
            with self.subTest(kind):
                if kind == "changed":
                    (kept / "VERSION").write_text("bad\n")
                else:
                    shutil.rmtree(kept)
                if kind == "empty":
                    kept.mkdir()
                elif kind == "file":
                    kept.write_text("")
                elif kind == "link":
                    kept.symlink_to(self.code)
                self.assertEqual(entry.keep(tree), kept)
                self.assertFalse(kept.is_symlink())
                self.assertEqual(entry.checksum(entry.entries(kept)), kept.name)
        self.assertEqual(list(self.cache.glob("new-*")), [])
        self.assertTrue((self.code / ".ravdo/pin.json").is_file())  # the link was not followed

    def test_a_damaged_entry_that_goes_while_it_is_read_is_fetched_again(self):
        pin = self.in_process()
        kept, entries, gone = entry.keep(self.source / "framework"), entry.entries, []

        def vanishing(folder):
            if folder == kept and not gone:
                gone.append(folder)
                raise FileNotFoundError(2, "No such file or directory", str(folder))
            return entries(folder)

        with (
            patch.object(entry, "entries", vanishing),
            patch("sys.stderr"),
            entry.release(pin, str(self.source)) as tree,
        ):
            self.assertEqual(tree, kept)
        self.assertTrue(gone)

    def test_without_a_pin_nothing_is_checked_or_written(self):
        shutil.rmtree(self.code / ".ravdo")
        shutil.copytree(self.source / "framework", self.code / ".ravdo")
        (self.code / ".ravdo/docs/guide.md").write_text("edited\n")
        done = self.run_it(RAVDO_SOURCE="relative", PYTHONDONTWRITEBYTECODE="1")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertFalse(self.cache.exists())
        self.assertFalse(list((self.code / ".ravdo").glob("*.local.*")))

    def test_the_entry_file_parses_on_an_old_python(self):
        ast.parse(ENTRY.read_text(), feature_version=(3, 6))


if __name__ == "__main__":
    unittest.main()
