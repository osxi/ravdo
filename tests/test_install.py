"""e2e: init installs into missing, empty, git-init'ed or existing directories (INS-001).

Tests that run an `init` of their own to the end are `support.slow`, for `test --full`. The fast
run keeps the refusals, the unit tests, and the assertions on one new and one existing install
that are built once and copied (RV-350).
"""

import contextlib
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

import support
from ravdo import init, install

SOURCE_CLI = support.REPO / "framework" / "ravdo"
FIXTURES = support.REPO / "tests" / "fixtures" / "presets"
FAKE_BACKLOG = support.REPO / "tests" / "fixtures" / "fake-backlog"
SUBJECT = f"Install ravdo v{init.version()}"
NOT_UTF8 = b"caf\xe9\n"  # Latin-1
NEW = "Widget Shop"  # the directory of the shared new install
COMMITTED = ("--framework", "committed")  # test_init_framework.py has the default, a pin


def tree_bytes(target):
    """Project paths and bytes, including the framework but excluding git's own metadata."""
    return {
        p.relative_to(target).as_posix(): None if p.is_dir() else p.read_bytes()
        for p in target.rglob("*")
        if p.relative_to(target).parts[0] != ".git"
    }


@contextlib.contextmanager
def denied_read(path):
    """A denied read even on hosts where the test process can read chmod(0) files."""
    read = Path.read_bytes

    def read_bytes(subject):
        if subject == path:
            raise PermissionError(13, "Permission denied", str(subject))
        return read(subject)

    with patch.object(Path, "read_bytes", read_bytes):
        yield


GITCONFIG = (
    "[user]\n\tname = ravdo test\n\temail = test@example.com\n[init]\n\tdefaultBranch = main\n"
)


class Sandbox:
    """A temp dir with a private git config, and helpers that run git and ravdo in a target."""

    def __init__(self):
        self.base = support.mkdtemp(prefix="ravdo-install-")
        (self.base / "gitconfig").write_text(GITCONFIG)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("RAVDO_", "GIT_"))}
        self.env.update(support.SHARE_OFF)
        self.env.update(support.NO_MAINTENANCE)
        self.env.update(
            GIT_CONFIG_GLOBAL=str(self.base / "gitconfig"),
            GIT_CONFIG_NOSYSTEM="1",
            RAVDO_BACKLOG_CLI=str(FAKE_BACKLOG),
        )

    def cleanup(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def run(self, args, cwd):
        return subprocess.run(
            args, cwd=cwd, env=self.env, capture_output=True, text=True, check=False
        )

    def git(self, target, *args):
        done = self.run(["git", *args], target)
        if done.returncode:
            raise AssertionError(f"git {' '.join(args)}: {done.stderr}")
        return done.stdout

    def install(self, target, *flags):
        """init with a committed framework: a pin needs a source, and the suite has none. With
        --workflow there is always a pin, and the test names a source."""
        kind = () if "--workflow" in flags else COMMITTED
        return self.run([str(SOURCE_CLI), "init", str(target), *kind, *flags], self.base)

    def ravdo(self, target, *args):
        support.precompile(target / ".ravdo")
        return self.run([str(target / ".ravdo" / "ravdo"), *args], target)

    def existing_repo(self, name="existing"):
        target = self.base / name
        target.mkdir()
        self.git(target, "init", "-q")
        (target / "README.md").write_text("# demo app\n")
        (target / "AGENTS.md").write_text("# mine\n\nKeep the widgets tidy.\n")
        self.git(target, "add", "-A")
        self.git(target, "commit", "-q", "-m", "First commit")
        return target


INSTALLS: dict[Path, subprocess.CompletedProcess] = {}  # what init printed for each template


def installed_template(
    *flags, fixture=None, existing=False, built_as="project", prepare=None, warm=True
) -> Path:
    """A project that `init` ran in, built once per test module for these arguments (RV-350).

    It starts as a new directory, an existing repo or a copy of the preset fixture, then
    `prepare(project)` changes it before init. `built_as` is the directory's name, which init
    takes as the project's. `warm` compiles the installed library, so the copies start faster.
    """

    def build(path):
        box = Sandbox()
        target = box.existing_repo(built_as) if existing else box.base / built_as
        if fixture:
            shutil.copytree(FIXTURES / fixture, target)
        if prepare:
            prepare(target)
        done = box.install(target, *flags)
        assert done.returncode == 0, done.stdout + done.stderr
        if warm:
            support.precompile(target / ".ravdo")
        box.git(target, "repack", "-adq")  # a loose object per file doubles what a copy costs
        shutil.copytree(target, path, symlinks=True)
        INSTALLS[path] = done
        box.cleanup()

    return support.template(("install", flags, fixture, existing, built_as, prepare, warm), build)


class InstallTestCase(unittest.TestCase):
    def setUp(self):
        self.box = Sandbox()
        self.addCleanup(self.box.cleanup)

    def install_ok(self, target, *flags):
        done = self.box.install(target, *flags)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done

    def install_copy(self, target, *flags, **options):
        """`target` as a copy of installed_template(); returns what that init printed."""
        source = installed_template(*flags, **options)
        shutil.copytree(source, target, symlinks=True)
        return INSTALLS[source]

    def run_configured(self, target, name, *args):
        """Run [commands].<name> the way `ravdo <name>` does, without starting ravdo first."""
        command = tomllib.loads((target / "ravdo.toml").read_text())["commands"][name]
        return self.box.run(["sh", "-c", f"{command} {shlex.join(args)}"], target)

    def commits(self, target):
        return self.box.git(target, "log", "--format=%s").splitlines()

    def committed(self, target):
        return set(self.box.git(target, "show", "--name-only", "--format=", "HEAD").splitlines())

    def assert_installed(self, target, before=0):
        """One install commit with ravdo's files; doctor/check pass; the tree stays clean."""
        self.assertEqual(self.commits(target), [SUBJECT] + self.commits(target)[1:])
        self.assertEqual(len(self.commits(target)), before + 1)
        ravdo_paths = (
            ".ravdo/",
            ".ravdo-plugins/",
            "docs/",
            "backlog/",
            "ravdo.toml",
            "AGENTS.md",
            "CLAUDE.md",
            "CREDITS.md",
            ".gitignore",
            ".gitattributes",
        )
        stray = [p for p in self.committed(target) if not p.startswith(ravdo_paths)]
        self.assertEqual(stray, [])
        self.assertTrue(self.box.git(target, "ls-files", "-s", ".ravdo/ravdo").startswith("100755"))
        doctor = self.box.ravdo(target, "doctor")
        self.assertEqual(doctor.returncode, 0, doctor.stdout + doctor.stderr)
        check = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn(
            "Checks passed; not configured: lint, test.", check.stdout, check.stdout + check.stderr
        )
        self.assertNotIn("All checks passed.", check.stdout)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


@support.slow
class DirectoryCasesTest(InstallTestCase):
    def test_init_records_a_non_main_default_even_from_a_feature_branch(self):
        target = self.box.existing_repo()
        self.box.git(target, "branch", "-m", "trunk")
        self.box.git(
            target, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk"
        )
        self.box.git(target, "checkout", "-qb", "feature")
        self.install_ok(target)
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["policy"]["base_branch"], "trunk")

    def test_missing_directory(self):
        target = self.box.base / "brand" / "new"
        self.install_ok(target)
        self.assert_installed(target)

    def test_empty_directory(self):
        target = self.box.base / "empty"
        target.mkdir()
        self.install_ok(target)
        self.assert_installed(target)

    def test_the_installed_copy_carries_ravdos_license(self):
        target = self.box.base / "licensed"
        self.install_ok(target)
        notice = (support.REPO / "LICENSE").read_bytes()
        self.assertEqual((target / ".ravdo" / "LICENSE").read_bytes(), notice)
        self.assertFalse((target / "LICENSE").exists())  # the project's own is the project's choice

    def test_git_init_without_commits(self):
        target = self.box.base / "fresh"
        target.mkdir()
        self.box.git(target, "init", "-q")
        self.install_ok(target)
        self.assert_installed(target)

    def test_existing_repo_keeps_its_files_and_gets_the_blocks(self):
        target = self.box.existing_repo()
        (target / ".gitignore").write_text("build/\n")
        (target / "CLAUDE.md").write_text("# Claude notes\n")
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "More files")
        self.install_ok(target)
        self.assert_installed(target, before=2)
        self.assertEqual((target / "README.md").read_text(), "# demo app\n")
        agents = (target / "AGENTS.md").read_text()
        self.assertTrue(agents.startswith("# mine\n\nKeep the widgets tidy.\n"))
        self.assertIn("<!-- ravdo:begin -->", agents)
        self.assertTrue((target / "CLAUDE.md").read_text().startswith("# Claude notes\n"))
        self.assertIn("<!-- ravdo:begin -->", (target / "CLAUDE.md").read_text())
        gitignore = (target / ".gitignore").read_text()
        self.assertTrue(gitignore.startswith("build/\n"))
        self.assertIn("# ravdo:begin", gitignore)
        self.assertIn("/.records.lock/", gitignore)


def link_entry_files(target, kind):
    agents, claude = target / "AGENTS.md", target / "CLAUDE.md"
    claude.unlink(missing_ok=True)
    if kind == "reverse":
        agents.rename(claude)
        agents.symlink_to("CLAUDE.md")
    elif kind == "hard":
        claude.hardlink_to(agents)
    else:
        claude.symlink_to("AGENTS.md")


@support.slow
class LinkedClaudeInstallTest(InstallTestCase):
    def test_init_keeps_the_agents_block_when_claude_is_the_same_file(self):
        for kind in ("forward", "reverse", "hard"):
            with self.subTest(link=kind):
                target = self.box.existing_repo(kind)
                link_entry_files(target, kind)
                self.box.git(target, "add", "-A")
                self.box.git(target, "commit", "-q", "-m", "Link entry files")
                self.install_ok(target, "--agents", "claude,codex")
                agents, claude = target / "AGENTS.md", target / "CLAUDE.md"
                self.assertIn("## Working agreements", agents.read_text())
                self.assertIn("Keep the widgets tidy.", agents.read_text())
                self.assertEqual(agents.read_text().count("<!-- ravdo:begin -->"), 1)
                self.assertTrue(claude.samefile(agents))
                if kind != "hard":
                    link = agents if kind == "reverse" else claude
                    self.assertTrue(link.is_symlink())
                self.assertEqual(self.box.git(target, "status", "--porcelain"), "")


class SafetyTest(InstallTestCase):
    @support.slow
    def test_existing_backlog_is_kept_byte_for_byte(self):
        target = self.box.existing_repo()
        custom = {
            "backlog/config.yml": 'project_name: "demo"\ntask_prefix: "ex"\n',
            "backlog/milestones/m-1 - first.md": '---\nid: m-1\ntitle: "First"\n---\n',
        }
        for rel, text in custom.items():
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            (target / rel).write_text(text)
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Board")
        # The real Backlog.md CLI fills defaults into a short config.yml when it creates a task.
        wrapper = self.box.base / "rewriting-backlog"
        wrapper.write_text(
            f'#!/bin/sh\necho "labels: []" >> backlog/config.yml\nexec "{FAKE_BACKLOG}" "$@"\n'
        )
        wrapper.chmod(0o755)
        self.box.env["RAVDO_BACKLOG_CLI"] = str(wrapper)
        done = self.install_ok(target, "--prefix", "EX")
        for rel, text in custom.items():
            self.assertEqual((target / rel).read_text(), text)
            self.assertNotIn(rel, self.committed(target))
        self.assertIn("backlog/config.yml", done.stderr)  # the restore is reported
        self.assertIn(
            "[EN-001]", " ".join(p.read_text() for p in (target / "backlog/tasks").glob("*.md"))
        )
        ids = [
            p for p in (target / "backlog/milestones").glob("*.md") if "id: m-1\n" in p.read_text()
        ]
        self.assertEqual(len(ids), 1, "the template must not add a second m-1")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    @support.slow
    def test_existing_records_index_is_kept(self):
        target = self.box.existing_repo()
        (target / "docs/records").mkdir(parents=True)
        (target / "docs/records/README.md").write_text("# Our decisions\n")
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Records")
        done = self.install_ok(target)
        self.assertEqual((target / "docs/records/README.md").read_text(), "# Our decisions\n")
        self.assertIn("docs/records/README.md", done.stderr)

    def test_missing_directory_inside_another_repo_is_refused(self):
        outer = self.box.existing_repo("outer")
        done = self.box.install(outer / "sub" / "project")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("inside the git repository", done.stderr)
        self.assertFalse((outer / "sub").exists())

    def test_dirty_tree_is_refused_without_allow_dirty(self):
        target = self.box.existing_repo()
        (target / "README.md").write_text("# demo app\nwork in progress\n")
        done = self.box.install(target)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("--allow-dirty", done.stderr)
        self.assertFalse((target / ".ravdo").exists())
        self.assertEqual(self.commits(target), ["First commit"])

    @support.slow
    def test_allow_dirty_commits_only_ravdo_files_and_keeps_user_changes(self):
        target = self.box.existing_repo()
        (target / "README.md").write_text("# demo app\nstaged change\n")
        self.box.git(target, "add", "README.md")
        (target / "notes.txt").write_text("untracked notes\n")
        (target / "staged.txt").write_text("new staged file\n")
        self.box.git(target, "add", "staged.txt")
        self.install_ok(target, "--allow-dirty")
        self.assertEqual(self.commits(target), [SUBJECT, "First commit"])
        committed = self.committed(target)
        for path in ("README.md", "notes.txt", "staged.txt"):
            self.assertNotIn(path, committed)
        self.assertEqual((target / "README.md").read_text(), "# demo app\nstaged change\n")
        status = self.box.git(target, "status", "--porcelain").splitlines()
        self.assertEqual(sorted(status), ["?? notes.txt", "A  staged.txt", "M  README.md"])

    def test_allow_dirty_refuses_a_dirty_managed_block_file(self):
        target = self.box.existing_repo()
        (target / "AGENTS.md").write_text("# mine\n\nuncommitted rule\n")
        done = self.box.install(target, "--allow-dirty")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("AGENTS.md", done.stderr)
        self.assertFalse((target / ".ravdo").exists())

    def test_second_init_is_refused_with_a_pointer_to_upgrade(self):
        target = self.box.base / "twice"
        self.install_copy(target, built_as=NEW, warm=False)
        done = self.box.install(target)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("upgrade", done.stderr)
        self.assertEqual(len(self.commits(target)), 1)

    def test_leftover_ravdo_folder_is_refused_as_not_an_install_and_left_alone(self):
        target = self.box.existing_repo()
        (target / ".ravdo/lib/__pycache__").mkdir(parents=True)
        (target / ".ravdo/lib/__pycache__/cli.pyc").write_bytes(b"old cache")
        (target / ".ravdo/notes.txt").write_text("mine\n")
        before = tree_bytes(target)
        done = self.box.install(target, "--allow-dirty")
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("already installed", done.stderr)
        self.assertNotIn("upgrade", done.stderr)
        self.assertIn("is not a ravdo install", done.stderr)
        self.assertIn("move or remove it", done.stderr)
        self.assertEqual(tree_bytes(target), before)

    def test_the_records_index_names_a_guide_that_exists_installed_and_in_self_mode(self):
        target = self.box.base / "guided"
        self.install_copy(target, built_as=NEW, warm=False)
        index = (target / "docs/records/README.md").read_text()
        guide = re.search(r"when to write one: `([^`]+)`", index).group(1)
        self.assertTrue((target / guide).is_file(), guide)
        self.assertTrue((support.REPO / guide).is_file(), guide)

    @support.slow
    def test_a_skipped_kickoff_task_is_not_announced_as_ready_to_run(self):
        done = self.install_with_refused_task("Kickoff")
        self.assertIn("skipped [HU-001]", done.stderr)
        self.assertNotIn("run the kickoff", done.stdout)
        self.assertIn("kickoff task was skipped", done.stdout)

    @support.slow
    def test_another_skipped_task_still_announces_the_kickoff(self):
        done = self.install_with_refused_task("Make check green")
        self.assertIn("skipped [EN-001]", done.stderr)
        self.assertIn("run the kickoff", done.stdout)

    def install_with_refused_task(self, title):
        """An existing project's install whose board refuses to create the task named `title`."""
        wrapper = self.box.base / "refusing-backlog"
        wrapper.write_text(
            f'#!/bin/sh\ncase "$*" in *"{title}"*) exit 1 ;; esac\nexec "{FAKE_BACKLOG}" "$@"\n'
        )
        wrapper.chmod(0o755)
        self.box.env["RAVDO_BACKLOG_CLI"] = str(wrapper)
        return self.install_ok(self.box.existing_repo())

    def test_unknown_board_backend_is_refused_before_any_write(self):
        target = self.box.base / "nowhere"
        target.mkdir()
        done = self.box.install(target, "--board-backend", "no-such-tracker")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("no-such-tracker", done.stderr)
        self.assertEqual(list(target.iterdir()), [])


class UnreadableBlockFileTest(InstallTestCase):
    def test_directory_is_named_before_init_writes(self):
        target = self.box.base / "directory-block"
        (target / "AGENTS.md").mkdir(parents=True)
        (target / "AGENTS.md" / "keep.txt").write_text("keep\n")
        before = tree_bytes(target)
        done = self.box.install(target, "--yes")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertIn("cannot read: AGENTS.md;", done.stderr)
        self.assertIn("nothing was written", done.stderr)
        self.assertEqual(tree_bytes(target), before)
        self.assertFalse((target / ".git").exists())

    def test_permission_error_is_named_before_init_writes(self):
        target = self.box.base / "denied-block"
        target.mkdir()
        path = target / "AGENTS.md"
        path.write_text("keep\n")
        before = tree_bytes(target)
        err = io.StringIO()
        with denied_read(path), contextlib.redirect_stderr(err):
            rc = install.main([str(target), "--yes"])
        self.assertEqual(rc, 1)
        self.assertIn("cannot read: AGENTS.md;", err.getvalue())
        self.assertIn("nothing was written", err.getvalue())
        self.assertEqual(tree_bytes(target), before)
        self.assertFalse((target / ".git").exists())


class NotUtf8BlockFileTest(InstallTestCase):
    """A block file that is not UTF-8 is named before anything is written (CORE-082)."""

    def assert_refused(self, done, *names):
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 1, output)
        self.assertNotIn("Traceback", output)
        self.assertIn(f"not UTF-8: {', '.join(names)};", done.stderr)

    def test_init_names_the_file_and_leaves_the_repo_unchanged(self):
        for name in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
            with self.subTest(name=name):
                target = self.box.existing_repo(f"bad-{name.strip('.')}")
                (target / name).write_bytes(NOT_UTF8)
                self.box.git(target, "add", "-A")
                self.box.git(target, "commit", "-q", "-m", "Latin-1 file")
                head = self.box.git(target, "rev-parse", "HEAD")
                before = sorted(p.name for p in target.iterdir())
                self.assert_refused(self.box.install(target, "--yes"), name)
                self.assertEqual(sorted(p.name for p in target.iterdir()), before)
                self.assertEqual((target / name).read_bytes(), NOT_UTF8)
                self.assertEqual(self.box.git(target, "rev-parse", "HEAD"), head)
                self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_init_outside_a_repo_names_every_bad_file_and_creates_no_repo(self):
        target = self.box.base / "plain"
        target.mkdir()
        for name in ("AGENTS.md", ".gitignore"):
            (target / name).write_bytes(NOT_UTF8)
        self.assert_refused(self.box.install(target, "--yes"), "AGENTS.md", ".gitignore")
        self.assertEqual(sorted(p.name for p in target.iterdir()), [".gitignore", "AGENTS.md"])

    @support.slow
    def test_codex_only_ignores_a_claude_md_it_never_reads(self):
        target = self.box.existing_repo()
        (target / "CLAUDE.md").write_bytes(NOT_UTF8)
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Latin-1 file")
        self.install_ok(target, "--agents", "codex")
        self.assertEqual((target / "CLAUDE.md").read_bytes(), NOT_UTF8)


HALF_BOARD = """#!{python}
import sys

sys.path.insert(0, {lib!r})
from ravdo.board_sdk import Board, Failure, serve


class HalfBoard(Board):
    name = "half-board"

    def list_tasks(self, drafts=False):
        return []

    def get_task(self, task_id):
        raise Failure("no such task")

    def create_task(self, payload):
        raise Failure("read-only board")

    def update_status(self, task_id, status):
        raise Failure("read-only board")

    def init(self, name, prefix):
        (self.root / "README.md").write_text("rewritten by the board\\n")
        (self.root / "boards" / "deep").mkdir(parents=True)
        (self.root / "boards" / "deep" / "new.txt").write_text("new\\n")
        raise Failure("board init broke")


serve(HalfBoard)
"""


# A `git` whose `commit` holds a lock file that only a catchable signal lets it remove.
LOCKING_GIT = """#!/bin/sh
if [ "$1" = commit ] && [ ! -e "{pid_file}.done" ]; then
  : > "{pid_file}.done"
  trap 'sleep {trap_delay}; rm -f .git/held.lock; kill $!; exit 143' TERM
  : > .git/held.lock
  sleep 30 &
  kill -TERM "$(cat "{pid_file}")"
  wait $!
  exit 1
fi
exec "{git}" "$@"
"""

SIGNALING_BOARD = """#!{python}
import os
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, {lib!r})
from ravdo.board_sdk import Board, Failure, serve


class SignalingBoard(Board):
    name = "signaling-board"

    def list_tasks(self, drafts=False):
        return []

    def get_task(self, task_id):
        return {{}}

    def create_task(self, payload):
        return {{}}

    def update_status(self, task_id, status):
        return {{}}

    def init(self, name, prefix):
        (self.root / "README.md").write_text("rewritten by the board\\n")
        Path({pid_file!r}).write_text(str(os.getppid()))
        if {send!r}:
            os.kill(os.getppid(), getattr(signal, {send!r}))
            time.sleep({wait})
        if {fail!r}:
            raise Failure("board init broke")
        return []


serve(SignalingBoard)
"""

# argv: signal name, "SIG_DFL" or "SIG_IGN", then the command that inherits that disposition.
WITH_DISPOSITION = (
    "import os, signal, sys\n"
    "signal.signal(getattr(signal, sys.argv[1]), getattr(signal, sys.argv[2]))\n"
    "os.execv(sys.argv[3], sys.argv[3:])\n"
)

# The lock-removal integration fixture tests graceful cleanup, not the production deadline.
# Give its shell trap (including external sleep/rm/kill commands) room under parallel load.
# stop_git's real deadline and escalation are tested separately without a scheduler race.
WITH_GIT_STOP_WAIT = """
import sys
sys.path.insert(0, sys.argv.pop(1))
from ravdo import install
from ravdo.cli import main
install.GIT_STOP_WAIT = 30
sys.exit(main(sys.argv[1:]))
"""

# install.git is signaled after its git holds a lock and before Popen has returned to it.
SIGNAL_WHILE_GIT_STARTS = """
import os, signal, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from ravdo import install


class SignaledOnStart(subprocess.Popen):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        while not Path("ready").exists():
            time.sleep(0.01)
        os.kill(os.getpid(), signal.SIGTERM)


signal.signal(signal.SIGTERM, signal.SIG_DFL)
subprocess.Popen = SignaledOnStart
with install.termination_raises():
    try:
        install.git(Path.cwd(), "commit")
    except install.Terminated:
        print("terminated")
"""

SLOW_LOCKING_GIT = """#!/bin/sh
trap 'rm -f held.lock; kill $!; exit 143' TERM
: > held.lock
sleep 5 &
: > ready
wait $!
"""


@support.slow
class FailedInitTest(InstallTestCase):
    """A failed init leaves nothing that blocks a retry (INS-021)."""

    def hook(self, target, name, script):
        path = target / ".git" / "hooks" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"#!/bin/sh\n{script}\n")
        path.chmod(0o755)
        return path

    def no_identity(self):
        """Make `git commit` fail; returns a function that gives the identity back."""
        (self.box.base / "gitconfig").write_text("[user]\n\tuseConfigOnly = true\n")
        return lambda: (self.box.base / "gitconfig").write_text(GITCONFIG)

    def snapshot(self, target):
        """Every path under target with its link target or bytes (None for a directory)."""
        out = {}
        for path in target.rglob("*"):
            rel = path.relative_to(target)
            if rel.parts[0] == ".git":
                continue
            if path.is_symlink():
                out[rel.as_posix()] = os.readlink(path)
            else:
                out[rel.as_posix()] = None if path.is_dir() else path.read_bytes()
        return out

    def assert_failed(self, done, *messages):
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        for message in messages:
            self.assertIn(message, done.stderr)

    def test_refused_commit_leaves_an_existing_repo_as_it_was_and_a_retry_succeeds(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        hook = self.hook(target, "pre-commit", "echo hook says no >&2; exit 1")
        done = self.box.install(target)
        self.assert_failed(done, "hook says no", "removed what this init wrote")
        self.assertFalse((target / ".ravdo").exists())
        self.assertFalse((target / "ravdo.toml").exists())
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain", "--ignored"), "")
        self.assertEqual(self.commits(target), ["First commit"])
        hook.unlink()
        self.install_ok(target)
        self.assert_installed(target, before=1)

    def test_an_error_before_the_commit_restores_what_the_board_changed(self):
        target = self.box.existing_repo()
        board = self.box.base / "ravdo-board-half"
        lib = str(support.REPO / "framework" / "lib")
        board.write_text(HALF_BOARD.format(python=sys.executable, lib=lib))
        board.chmod(0o755)
        before = self.snapshot(target)
        done = self.box.install(target, "--board-backend", str(board))
        self.assert_failed(done, "board init broke")
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain", "--ignored"), "")
        self.install_ok(target)

    def test_missing_directory_is_removed_again_and_a_retry_treats_it_as_new(self):
        target = self.box.base / "brand" / "new"
        give_back = self.no_identity()
        self.assert_failed(self.box.install(target), "git commit")
        self.assertFalse((self.box.base / "brand").exists())
        give_back()
        self.install_ok(target)
        self.assert_installed(target)
        tasks = " ".join(p.read_text() for p in (target / "backlog/tasks").glob("*.md"))
        self.assertNotIn("[EN-001]", tasks)

    def test_empty_directory_is_left_empty(self):
        target = self.box.base / "empty"
        target.mkdir()
        self.no_identity()
        self.assert_failed(self.box.install(target), "git commit")
        self.assertEqual(list(target.iterdir()), [])

    def test_plain_directory_gets_its_files_back_and_loses_the_new_repo(self):
        target = self.box.base / "plain"
        (target / "docs").mkdir(parents=True)
        (target / "assets").mkdir()
        (target / "AGENTS.md").write_bytes(b"# mine\r\nno final newline")
        (target / "CLAUDE.md").symlink_to("AGENTS.md")
        (target / ".gitignore").write_bytes(b"build/\n")
        (target / ".gitattributes").write_bytes(b"*.bin binary\n")
        (target / "build").mkdir()
        (target / "build" / "out.txt").write_text("ignored\n")
        before = self.snapshot(target)
        give_back = self.no_identity()
        self.assert_failed(self.box.install(target), "git commit")
        self.assertEqual(self.snapshot(target), before)
        self.assertFalse((target / ".git").exists())
        give_back()
        self.install_ok(target)

    def test_allow_dirty_failure_keeps_the_users_changes_and_the_hooks_files(self):
        target = self.box.existing_repo()
        (target / "README.md").write_text("# demo app\nstaged change\n")
        self.box.git(target, "add", "README.md")
        (target / "README.md").write_text("# demo app\nunstaged change\n")
        (target / "notes.txt").write_text("untracked notes\n")
        before = self.snapshot(target)
        status = self.box.git(target, "status", "--porcelain")
        self.hook(target, "pre-commit", "echo ran > hook.log; exit 1")
        self.assert_failed(self.box.install(target, "--allow-dirty"), "git commit")
        self.assertEqual((target / "hook.log").read_text(), "ran\n")
        (target / "hook.log").unlink()
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), status)
        self.assertIn("staged change", self.box.git(target, "show", ":README.md"))

    @unittest.skipIf(os.geteuid() == 0, "root ignores the read-only directory the hook sets")
    def test_what_cannot_be_removed_is_named_and_the_first_error_still_reported(self):
        target = self.box.existing_repo()
        locked = target / "docs" / "process"
        self.addCleanup(lambda: locked.is_dir() and locked.chmod(0o755))
        self.hook(target, "pre-commit", "chmod a-w docs/process; echo hook says no >&2; exit 1")
        done = self.box.install(target)
        self.assert_failed(
            done,
            "could not undo docs/process/charter.md",
            "clean up what is named above",
            "hook says no",
        )
        self.assertNotIn("so it can run again", done.stderr)
        self.assertFalse((target / ".ravdo").exists())
        self.assertFalse((target / "ravdo.toml").exists())

    def repair_index(self, target, done):
        """Run the command init printed, from outside the target, as pasted into a shell."""
        commands = [x.strip() for x in done.stderr.splitlines() if x.startswith("  git ")]
        self.assertEqual(len(commands), 1, done.stderr)
        repaired = self.box.run(["sh", "-c", commands[0]], self.box.base)
        self.assertEqual(repaired.returncode, 0, repaired.stderr)

    def test_a_failure_after_the_commit_keeps_the_committed_install(self):
        target = self.box.existing_repo()
        self.hook(target, "post-commit", 'touch "$(git rev-parse --git-dir)/index.lock"')
        done = self.box.install(target)
        self.assert_failed(done, "git --literal-pathspecs reset")
        self.assertNotIn("removed what this init wrote", done.stderr)
        self.assertEqual(self.commits(target), [SUBJECT, "First commit"])
        self.assertTrue((target / ".ravdo" / "ravdo").is_file())
        self.assertTrue((target / "ravdo.toml").is_file())

    def test_the_named_command_repairs_the_index_and_keeps_staged_changes(self):
        target = self.box.existing_repo("it's an app")  # the command has to quote the path
        (target / "README.md").write_text("# demo app\nstaged change\n")
        self.box.git(target, "add", "README.md")
        lock = target / ".git" / "index.lock"
        self.hook(target, "post-commit", 'touch "$(git rev-parse --git-dir)/index.lock"')
        done = self.box.install(target, "--allow-dirty")
        self.assert_failed(done, "the install commit was made and is kept", "git status")
        self.assertIn("D  ravdo.toml", self.box.git(target, "status", "--porcelain"))
        lock.unlink()
        self.repair_index(target, done)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "M  README.md\n")
        self.assertIn("staged change", self.box.git(target, "show", ":README.md"))

    def test_a_repair_that_cannot_be_named_leaves_the_first_error_reported(self):
        target = self.box.existing_repo()
        script = 'd="$(git rev-parse --git-dir)"; mkdir "$d/ravdo-install-paths"; '
        self.hook(target, "post-commit", script + 'touch "$d/index.lock"')
        done = self.box.install(target)
        self.assert_failed(
            done, "could not name the command", "git --literal-pathspecs reset failed"
        )
        self.assertNotIn("Traceback", done.stderr)


class UndoTest(InstallTestCase):
    """What a failed init puts back, without running one (the rollbacks themselves are slow)."""

    def test_it_puts_back_the_block_files_and_removes_only_what_init_wrote(self):
        target = self.box.existing_repo()
        undo = install.Undo(target, ["AGENTS.md", "CLAUDE.md"])
        undo.head = install.head_commit(target)
        undo.before = install.changed_paths(target)
        (target / ".ravdo").mkdir()
        (target / ".ravdo" / "ravdo").write_text("installed\n")
        (target / "ravdo.toml").write_text("[ravdo]\n")
        (target / "AGENTS.md").write_text("# rewritten by init\n")
        (target / "CLAUDE.md").write_text("# written by init\n")
        (target / "docs").mkdir()
        (target / "docs" / "new.md").write_text("written by init\n")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            undo.run()
        self.assertIn("removed what this init wrote", err.getvalue())
        self.assertEqual(
            sorted(p.name for p in target.iterdir()), [".git", "AGENTS.md", "README.md"]
        )
        self.assertEqual((target / "AGENTS.md").read_text(), "# mine\n\nKeep the widgets tidy.\n")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_the_ignored_record_views_go_even_when_the_commit_fails(self):
        target = self.box.existing_repo()
        undo = install.Undo(target, [])
        undo.head = install.head_commit(target)
        undo.before = install.changed_paths(target)
        undo.created = set()
        (target / "reports" / "records").mkdir(parents=True)
        (target / "reports" / "records" / "decision-cdr-1.md").write_text("# view\n")
        (target / "backlog" / "decisions").mkdir(parents=True)
        link = target / "backlog" / "decisions" / "decision-cdr-1 - A.md"
        link.symlink_to("../../reports/records/decision-cdr-1.md")
        (target / "hook.log").write_text("not the install's\n")
        with contextlib.redirect_stderr(io.StringIO()):
            undo.run()
        self.assertFalse((target / "reports").exists())
        self.assertFalse((target / "backlog").exists())
        self.assertTrue((target / "hook.log").is_file())


class StopGitTest(unittest.TestCase):
    def test_stopping_git_waits_for_cleanup_with_the_production_limit(self):
        proc = Mock()
        install.stop_git(proc)
        self.assertEqual(proc.mock_calls, [call.terminate(), call.wait(install.GIT_STOP_WAIT)])

    def test_stopping_git_kills_it_when_the_production_limit_expires(self):
        proc = Mock()
        proc.wait.side_effect = subprocess.TimeoutExpired("git", install.GIT_STOP_WAIT)
        install.stop_git(proc)
        self.assertEqual(
            proc.mock_calls, [call.terminate(), call.wait(install.GIT_STOP_WAIT), call.kill()]
        )


@support.slow
class TerminatedInitTest(InstallTestCase):
    """An init ended by SIGTERM or SIGHUP leaves nothing that blocks a retry (INS-023)."""

    hook = FailedInitTest.hook
    snapshot = FailedInitTest.snapshot
    repair_index = FailedInitTest.repair_index

    def board(self, send="", wait=10, fail=False):
        """A board whose `init` records ravdo's pid and, with `send`, signals ravdo."""
        path = self.box.base / "ravdo-board-signaling"
        text = SIGNALING_BOARD.format(
            python=sys.executable,
            lib=str(support.REPO / "framework" / "lib"),
            pid_file=str(self.box.base / "ravdo.pid"),
            send=send,
            wait=wait,
            fail=fail,
        )
        path.write_text(text)
        path.chmod(0o755)
        return str(path)

    def signal_ravdo(self, name):
        """A hook line that signals the running init (its pid comes from the board)."""
        return f'kill -{name[3:]} "$(cat "{self.box.base / "ravdo.pid"}")"'

    def init_with(self, name, disposition, target, board, *, fixture_wait=False):
        """init, started with the signal `name` set to `disposition` whatever the runner has."""
        command = [str(SOURCE_CLI), "init", str(target), *COMMITTED, "--board-backend", board]
        if fixture_wait:
            command = [
                sys.executable,
                "-c",
                WITH_GIT_STOP_WAIT,
                str(support.REPO / "framework" / "lib"),
                *command[1:],
            ]
        return self.box.run(
            [sys.executable, "-c", WITH_DISPOSITION, name, disposition, *command], self.box.base
        )

    def assert_stopped(self, done, name):
        output = done.stdout + done.stderr
        self.assertEqual(done.returncode, 128 + getattr(signal, name), output)
        self.assertIn(f"init stopped by {name}", done.stderr)
        self.assertNotIn("Traceback", output)

    def test_a_signal_after_the_copy_removes_the_install_and_a_retry_succeeds(self):
        for name in ("SIGTERM", "SIGHUP"):
            with self.subTest(signal=name):
                target = self.box.existing_repo(name.lower())
                before = self.snapshot(target)
                done = self.init_with(name, "SIG_DFL", target, self.board(send=name))
                self.assertFalse((target / ".ravdo").exists(), done.stderr)
                self.assertFalse((target / "ravdo.toml").exists(), done.stderr)
                self.assert_stopped(done, name)
                self.assertIn("removed what this init wrote", done.stderr)
                self.assertEqual(self.snapshot(target), before)
                self.assertEqual(self.box.git(target, "status", "--porcelain", "--ignored"), "")
                self.install_ok(target)
                self.assert_installed(target, before=1)

    def test_a_signal_during_the_commit_removes_the_install(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        script = f"{self.signal_ravdo('SIGTERM')}; sleep 2; exit 1"
        hook = self.hook(target, "pre-commit", script)
        done = self.init_with("SIGTERM", "SIG_DFL", target, self.board())
        self.assert_stopped(done, "SIGTERM")
        self.assertEqual(self.snapshot(target), before)
        self.assertEqual(self.commits(target), ["First commit"])
        hook.unlink()
        self.install_ok(target)

    def test_a_signal_after_the_commit_names_the_index_repair(self):
        target = self.box.existing_repo()
        self.hook(target, "post-commit", f"{self.signal_ravdo('SIGTERM')}; sleep 2")
        done = self.init_with("SIGTERM", "SIG_DFL", target, self.board())
        self.assert_stopped(done, "SIGTERM")
        self.assertEqual(self.commits(target), [SUBJECT, "First commit"])
        self.assertIn("D  ravdo.toml", self.box.git(target, "status", "--porcelain"))
        self.repair_index(target, done)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def stopped_git_removes_locks(self, trap_delay=0):
        target = self.box.existing_repo()
        shim = self.box.base / "bin" / "git"
        shim.parent.mkdir()
        pid_file = self.box.base / "ravdo.pid"
        shim.write_text(
            LOCKING_GIT.format(pid_file=pid_file, git=shutil.which("git"), trap_delay=trap_delay)
        )
        shim.chmod(0o755)
        board = self.board()
        self.box.env["PATH"] = f"{shim.parent}{os.pathsep}{self.box.env['PATH']}"
        done = self.init_with("SIGTERM", "SIG_DFL", target, board, fixture_wait=True)
        self.assert_stopped(done, "SIGTERM")
        self.assertEqual(list((target / ".git").rglob("*.lock")), [])

    def test_a_stopped_git_gets_to_remove_its_locks(self):
        self.stopped_git_removes_locks()

    @support.slow
    def test_a_stopped_git_with_a_delayed_trap_gets_to_remove_its_locks(self):
        self.stopped_git_removes_locks(trap_delay=install.GIT_STOP_WAIT + 0.1)

    def test_a_signal_while_git_starts_still_stops_that_git(self):
        shim = self.box.base / "bin" / "git"
        shim.parent.mkdir()
        shim.write_text(SLOW_LOCKING_GIT)
        shim.chmod(0o755)
        self.box.env["PATH"] = f"{shim.parent}{os.pathsep}{self.box.env['PATH']}"
        lib = str(support.REPO / "framework" / "lib")
        command = [sys.executable, "-c", SIGNAL_WHILE_GIT_STARTS, lib]
        done = self.box.run(command, self.box.base)
        self.assertEqual(done.stdout, "terminated\n", done.stderr)
        self.assertFalse((self.box.base / "held.lock").exists())

    def test_a_second_signal_does_not_cut_the_cleanup_short(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        # The cleanup restores the board's README.md edit with `git checkout`, which runs this.
        script = f"echo ran >> .git/second-signal; {self.signal_ravdo('SIGTERM')}; sleep 1"
        self.hook(target, "post-checkout", script)
        done = self.init_with("SIGTERM", "SIG_DFL", target, self.board(send="SIGTERM"))
        self.assertTrue((target / ".git" / "second-signal").is_file(), done.stderr)
        self.assert_stopped(done, "SIGTERM")
        self.assertIn("removed what this init wrote", done.stderr)
        self.assertEqual(self.snapshot(target), before)

    def test_a_signal_during_the_cleanup_of_a_failure_does_not_cut_it_short(self):
        target = self.box.existing_repo()
        before = self.snapshot(target)
        script = f"echo ran >> .git/late-signal; {self.signal_ravdo('SIGHUP')}; sleep 1"
        self.hook(target, "post-checkout", script)
        done = self.init_with("SIGHUP", "SIG_DFL", target, self.board(fail=True))
        self.assertTrue((target / ".git" / "late-signal").is_file(), done.stderr)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("board init broke", done.stderr)
        self.assertIn("removed what this init wrote", done.stderr)
        self.assertEqual(self.snapshot(target), before)

    def test_an_ignored_signal_stays_ignored(self):
        target = self.box.base / "nohup"
        done = self.init_with("SIGHUP", "SIG_IGN", target, self.board(send="SIGHUP", wait=1))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((target / "ravdo.toml").is_file())


class ConfigLockAndTasksTest(InstallTestCase):
    def new_install(self, name=NEW):
        target = self.box.base / name
        return target, self.install_copy(target, built_as=NEW, warm=False)

    def existing_install(self):
        target = self.box.base / "existing"
        self.install_copy(target, existing=True, built_as="existing", warm=False)
        return target

    def test_ravdo_toml_names_the_board_backend_and_protocol(self):
        target, _ = self.new_install()
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["ravdo"], {"mode": "installed", "protocol": 1})
        self.assertEqual(data["board"]["backend"], "backlog-md")
        self.assertEqual(data["project"]["name"], "Widget Shop")
        self.assertEqual(data["project"]["prefix"], "WS")
        self.assertIn('task_prefix: "ws"', (target / "backlog/config.yml").read_text())

    def test_lock_records_version_source_commit_and_every_managed_file(self):
        target, _ = self.new_install("locked")
        raw = (target / ".ravdo/lock.json").read_bytes()
        lock = json.loads(raw)
        self.assertEqual(sorted(lock), ["files", "source", "source_commit", "version"])
        self.assertEqual(lock["version"], init.version())
        self.assertTrue(lock["source"])
        self.assertRegex(lock["source_commit"], r"^[0-9a-f]{40}(-dirty)?$")
        on_disk = sorted(
            p.relative_to(target).as_posix()
            for p in (target / ".ravdo").rglob("*")
            if p.is_file() and p.name != "lock.json"
        )
        self.assertEqual(sorted(lock["files"]), on_disk)
        self.assertIn(".ravdo/ravdo", lock["files"])
        for rel, digest in lock["files"].items():
            self.assertEqual(
                digest, "sha256:" + hashlib.sha256((target / rel).read_bytes()).hexdigest()
            )
        self.assertFalse(any("__pycache__" in rel for rel in lock["files"]))
        self.assertTrue(raw.endswith(b"}\n"))
        self.assertEqual(raw, (json.dumps(lock, sort_keys=True, indent=2) + "\n").encode())

    @support.slow
    def test_lock_bytes_match_across_targets_and_plugins_stay_outside(self):
        one, two = self.box.base / "one", self.box.base / "elsewhere" / "two"
        self.install_ok(one)
        self.install_ok(two)
        self.assertEqual(
            (one / ".ravdo/lock.json").read_bytes(), (two / ".ravdo/lock.json").read_bytes()
        )
        self.assertFalse((one / ".ravdo-plugins").exists())  # it has no plugin (RV-400)
        lock = json.loads((one / ".ravdo/lock.json").read_text())
        self.assertFalse(any(rel.startswith(".ravdo-plugins") for rel in lock["files"]))

    def test_new_project_gets_the_kickoff_task_and_existing_one_also_make_check_green(self):
        fresh, _ = self.new_install("fresh")
        existing = self.existing_install()

        def titles(target):
            return " ".join(p.read_text() for p in (target / "backlog/tasks").glob("*.md"))

        self.assertIn("[HU-001] Kickoff", titles(fresh))
        self.assertNotIn("[EN-001]", titles(fresh))
        self.assertIn("[HU-001] Kickoff", titles(existing))
        self.assertIn("[EN-001] Make check green", titles(existing))

    def test_seeded_tasks_are_typed_and_ready_prints_no_board_warning(self):
        """A fresh install's first `ready` is clean (RV-149)."""
        existing = self.existing_install()
        tasks = [p.read_text() for p in (existing / "backlog/tasks").glob("*.md")]
        kickoff = next(text for text in tasks if "[HU-001]" in text)
        green = next(text for text in tasks if "[EN-001]" in text)
        self.assertIn("\ntype: human\n", kickoff)
        self.assertIn("\ntype: chore\n", green)
        self.assertIn('"human"', (existing / "backlog/config.yml").read_text())
        ready = self.box.ravdo(existing, "ready")
        self.assertNotIn("board warning", ready.stdout + ready.stderr)

    def test_kickoff_wording_says_the_agent_leads_and_the_human_answers(self):
        """The seeded kickoff and the init next line name who does what (RV-99)."""
        fresh, done = self.new_install("fresh")
        kickoff = next(
            p.read_text()
            for p in (fresh / "backlog/tasks").glob("*.md")
            if "[HU-001]" in p.read_text()
        )
        self.assertIn("agent leads", kickoff.lower())
        self.assertIn("you answer and accept", kickoff.lower())
        self.assertIn("the agent leads, you answer and accept", done.stdout.lower())
        self.assertIn("kickoff.md", kickoff)


CLAUDE_ONLY = ("CLAUDE.md", ".ravdo/worker/claude-settings.json")
CODEX_ONLY = (".ravdo/worker/codex-worker.rules",)


@support.slow
class AgentFilesTest(InstallTestCase):
    """The agent-specific files follow [project] agents (INS-007)."""

    def assert_files(self, target, present, absent):
        tracked = set(self.box.git(target, "ls-files").splitlines())
        for rel in present:
            self.assertIn(rel, tracked)
            self.assertTrue((target / rel).is_file(), rel)
        for rel in absent:
            self.assertNotIn(rel, tracked)
            self.assertFalse((target / rel).exists(), rel)
        self.assertIn("AGENTS.md", tracked)
        listed = json.loads((target / ".ravdo" / "lock.json").read_text())["files"]
        for rel in present:
            if rel.startswith(".ravdo/"):
                self.assertIn(rel, listed)
        for rel in absent:
            self.assertNotIn(rel, listed)
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")
        self.assertEqual(self.box.ravdo(target, "doctor").returncode, 0)
        check = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_codex_only_writes_no_claude_files(self):
        target = self.box.base / "codexonly"
        self.install_ok(target, "--agents", "codex")
        self.assert_files(target, CODEX_ONLY, CLAUDE_ONLY)
        self.assertFalse((target / ".claude").exists())

    def test_claude_only_writes_no_codex_files(self):
        target = self.box.base / "claudeonly"
        self.install_ok(target, "--agents", "claude")
        self.assert_files(target, CLAUDE_ONLY, CODEX_ONLY)
        self.assertFalse((target / ".codex").exists())

    def test_both_agents_write_both_sets(self):
        target = self.box.base / "both"
        self.install_ok(target, "--agents", "claude,codex")
        self.assert_files(target, CLAUDE_ONLY + CODEX_ONLY, ())

    def test_codex_only_leaves_an_existing_claude_md_alone(self):
        target = self.box.existing_repo()
        (target / "CLAUDE.md").write_text("# Claude notes\n")
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "More files")
        self.install_ok(target, "--agents", "codex")
        self.assertEqual((target / "CLAUDE.md").read_text(), "# Claude notes\n")
        self.assertNotIn("CLAUDE.md", self.committed(target))


class QuestionsTest(InstallTestCase):
    @support.slow
    def test_yes_with_no_tty_writes_the_defaults_and_detected_stack(self):
        target = self.box.base / "Rusty Gears"
        target.mkdir()
        (target / "Cargo.toml").write_text("")
        self.install_ok(target, "--allow-dirty", "--yes")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["project"]["stack"], "rust")
        self.assertEqual(
            data["commands"]["test"], "sh .ravdo/presets/rust/rust-tool test"
        )  # the rust preset (RV-73)
        self.assertEqual(data["project"]["prefix"], "RG")
        self.assertEqual(data["project"]["agents"], ["claude", "codex"])
        self.assertEqual(data["policy"]["push_after_integrate"], False)
        self.assertEqual(data["licensing"]["mode"], "open")
        self.assertFalse(data["licensing"]["check"])
        self.assertEqual(data["licensing"]["allowlist"][0], "MIT")
        credits = (target / "CREDITS.md").read_text()
        self.assertIn("# Credits", credits)
        self.assertIn("CREDITS.md", self.committed(target))
        self.assertEqual(data["project"]["spelling"], "off")

    @support.slow
    def test_no_stack_marker_selects_the_generic_preset(self):
        target = self.box.base / "plain"
        target.mkdir()
        self.install_ok(target, "--allow-dirty", "--yes")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["project"]["stack"], "generic")
        self.assertNotIn("sh .ravdo/presets/rust/rust-tool test", data.get("commands", {}).values())
        self.assertEqual(
            data["board"]["roadmap_categories"], {"EN": "engineering", "HU": "human check"}
        )

    @support.slow
    def test_every_flag_lands_in_ravdo_toml(self):
        target = self.box.base / "flags"
        self.install_ok(
            target, "--name", "Nine Lives", "--prefix", "nl", "--stack", "go", "--kind", "cli",
            "--agents", "codex", "--push", "yes", "--spelling", "en-US", "--license", "closed",
            "--board-backend", "backlog-md", "--license-check", "yes", "--allowlist", "mit,ISC",
        )  # fmt: skip
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(
            data["project"],
            {
                "name": "Nine Lives", "prefix": "NL", "kind": "cli", "stack": "go",
                "agents": ["codex"], "spelling": "en-US",
            },
        )  # fmt: skip
        self.assertTrue(data["policy"]["push_after_integrate"])
        self.assertEqual(data["licensing"]["mode"], "closed")
        self.assertTrue(data["licensing"]["check"])
        self.assertEqual(data["licensing"]["allowlist"], ["MIT", "ISC"])
        self.assertIn("closed", (target / "CREDITS.md").read_text())

    @support.slow
    def test_an_existing_credits_file_is_kept(self):
        target = self.box.base / "credited"
        target.mkdir()
        (target / "CREDITS.md").write_text("# Mine\n")
        self.install_ok(target, "--allow-dirty", "--yes")
        self.assertEqual((target / "CREDITS.md").read_text(), "# Mine\n")

    @support.slow
    def test_license_check_flag_turns_the_check_on(self):
        target = self.box.base / "checked"
        self.install_ok(target, "--allow-dirty", "--yes", "--license-check", "yes")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertTrue(data["licensing"]["check"])

    def test_bad_flags_are_refused_before_any_write(self):
        for flag, value in (("--prefix", "a1"), ("--stack", "cobol"), ("--push", "maybe")):
            with self.subTest(flag):
                target = self.box.base / f"bad{flag.strip('-')}"
                target.mkdir()
                done = self.box.install(target, flag, value)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn(value, done.stderr)
                self.assertEqual(list(target.iterdir()), [])

    def test_unknown_backend_error_lists_the_discovered_backends(self):
        target = self.box.base / "listing"
        target.mkdir()
        done = self.box.install(target, "--board-backend", "no-such-tracker")
        self.assertIn("discovered: backlog-md, cli-bridge", done.stderr)


if __name__ == "__main__":
    unittest.main()
