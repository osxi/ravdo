"""e2e: init installs into missing, empty, git-init'ed or existing directories (INS-001).

Tests that run an `init` of their own to the end are `support.slow`, for `test --full`. The fast
run keeps the refusals, the unit tests, and the assertions on one new and one existing install
that are built once and copied (RV-350). What `init` refuses or plans is asked in this process, of
`install.main` or of the function that decides it, and one real command per kind of refusal has the
exit status and the message (RV-431). Installs that fail halfway are in test_install_stopped.py.
"""

import contextlib
import hashlib
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import tomllib
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import support
from ravdo import board_backend, config, init, init_questions, install, lock, presets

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


def in_this_process(command, env, framework=support.REPO / "framework"):
    """`command()`, a ravdo command, with the environment `env` and as the code of `framework`:
    its exit status and what it printed, as from a process of its own."""
    out, err = io.StringIO(), io.StringIO()
    with (
        patch.dict(os.environ, env, clear=True),
        patch.object(init, "FRAMEWORK", framework),
        patch.object(init, "REPO", framework.parent),
        contextlib.redirect_stdout(out),
        contextlib.redirect_stderr(err),
    ):
        code = command()
    return subprocess.CompletedProcess([], code, out.getvalue(), err.getvalue())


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

    def here(self, command, framework=support.REPO / "framework"):
        return in_this_process(command, self.env, framework)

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

    def init_here(self, target, *flags):
        """`init` in this process, for one that ends before its first write."""
        return self.box.here(lambda: install.main([str(target), "--yes", *COMMITTED, *flags]))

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

    def hook(self, target, name, script):
        path = target / ".git" / "hooks" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"#!/bin/sh\n{script}\n")
        path.chmod(0o755)
        return path

    def repair_index(self, target, done):
        """Run the `git` command that was printed, from outside the target, as in a shell."""
        commands = [x.strip() for x in done.stderr.splitlines() if x.startswith("  git ")]
        self.assertEqual(len(commands), 1, done.stderr)
        repaired = self.box.run(["sh", "-c", commands[0]], self.box.base)
        self.assertEqual(repaired.returncode, 0, repaired.stderr)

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
    def test_missing_directory(self):
        target = self.box.base / "brand" / "new"
        self.install_ok(target)
        self.assert_installed(target)

    def test_git_init_without_commits(self):
        target = self.box.base / "fresh"
        target.mkdir()
        self.box.git(target, "init", "-q")
        self.install_ok(target)
        self.assertEqual(self.commits(target), [SUBJECT])
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_existing_repo_keeps_its_files_and_gets_the_blocks_and_its_default_branch(self):
        target = self.box.existing_repo()
        (target / ".gitignore").write_text("build/\n")
        (target / "CLAUDE.md").write_text("# Claude notes\n")
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "More files")
        self.box.git(target, "branch", "-m", "trunk")
        self.box.git(
            target, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk"
        )
        self.box.git(target, "checkout", "-qb", "feature")
        self.install_ok(target)
        self.assert_installed(target, before=2)
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data["policy"]["base_branch"], "trunk")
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


class PreflightTest(InstallTestCase):
    """What init finds out about its target before anything else."""

    def test_which_targets_are_repositories_and_which_are_projects(self):
        empty, plain, fresh = (self.box.base / name for name in ("empty", "plain", "fresh"))
        for folder in (empty, plain, fresh):
            folder.mkdir()
        (plain / "notes.txt").write_text("mine\n")
        self.box.git(fresh, "init", "-q")
        cases = {
            self.box.base / "missing": (False, False),
            empty: (False, False),
            plain: (False, True),
            fresh: (True, False),
            self.box.existing_repo(): (True, True),
        }
        for target, found in cases.items():
            with self.subTest(target.name):
                self.assertEqual(install.preflight(target, install.parse([])), found)


class LinkedClaudeInstallTest(InstallTestCase):
    @support.slow
    def test_init_keeps_a_linked_claude_md_and_one_block(self):
        target = self.box.existing_repo()
        link_entry_files(target, "forward")
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Link entry files")
        self.install_ok(target, "--agents", "claude,codex")
        agents = (target / "AGENTS.md").read_text()
        self.assertIn("## Working agreements", agents)
        self.assertIn("Keep the widgets tidy.", agents)
        self.assertEqual(agents.count("<!-- ravdo:begin -->"), 1)
        self.assertEqual(os.readlink(target / "CLAUDE.md"), "AGENTS.md")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_the_agents_block_is_written_once_when_claude_is_the_same_file(self):
        for kind in ("forward", "reverse", "hard"):
            with self.subTest(link=kind):
                target = self.box.base / kind
                target.mkdir()
                (target / "AGENTS.md").write_text("# mine\n\nKeep the widgets tidy.\n")
                link_entry_files(target, kind)
                init.apply_blocks(target, config.Config(target, config.DEFAULTS))
                agents, claude = target / "AGENTS.md", target / "CLAUDE.md"
                self.assertIn("## Working agreements", agents.read_text())
                self.assertIn("Keep the widgets tidy.", agents.read_text())
                self.assertEqual(agents.read_text().count("<!-- ravdo:begin -->"), 1)
                self.assertTrue(claude.samefile(agents))
                if kind != "hard":
                    self.assertTrue((agents if kind == "reverse" else claude).is_symlink())


class SafetyTest(InstallTestCase):
    @support.slow
    def test_an_existing_board_records_index_and_credits_file_are_kept_byte_for_byte(self):
        target = self.box.existing_repo()
        custom = {
            "backlog/config.yml": 'project_name: "demo"\ntask_prefix: "ex"\n',
            "backlog/milestones/m-1 - first.md": '---\nid: m-1\ntitle: "First"\n---\n',
            "docs/records/README.md": "# Our decisions\n",
            "CREDITS.md": "# Mine\n",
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
        self.assertIn("kept the existing docs/records/README.md", done.stderr)
        self.assertIn(
            "[EN-001]", " ".join(p.read_text() for p in (target / "backlog/tasks").glob("*.md"))
        )
        ids = [
            p for p in (target / "backlog/milestones").glob("*.md") if "id: m-1\n" in p.read_text()
        ]
        self.assertEqual(len(ids), 1, "the template must not add a second m-1")
        self.assertEqual(self.box.git(target, "status", "--porcelain"), "")

    def test_missing_directory_inside_another_repo_is_refused(self):
        outer = self.box.existing_repo("outer")
        done = self.init_here(outer / "sub" / "project")
        self.assertEqual(done.returncode, 1)
        self.assertIn("inside the git repository", done.stderr)
        self.assertFalse((outer / "sub").exists())

    def test_dirty_tree_is_refused_without_allow_dirty(self):
        target = self.box.existing_repo()
        (target / "README.md").write_text("# demo app\nwork in progress\n")
        done = self.box.install(target)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("--allow-dirty", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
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
        done = self.init_here(target, "--allow-dirty")
        self.assertEqual(done.returncode, 1)
        self.assertIn("AGENTS.md has uncommitted changes", done.stderr)
        self.assertFalse((target / ".ravdo").exists())

    def test_second_init_is_refused_with_a_pointer_to_upgrade(self):
        target = self.box.base / "twice"
        self.install_copy(target, built_as=NEW, warm=False)
        done = self.init_here(target)
        self.assertEqual(done.returncode, 1)
        self.assertIn("run `.ravdo/ravdo upgrade` there instead", done.stderr)
        self.assertEqual(len(self.commits(target)), 1)

    def test_leftover_ravdo_folder_is_refused_as_not_an_install_and_left_alone(self):
        target = self.box.existing_repo()
        (target / ".ravdo/lib/__pycache__").mkdir(parents=True)
        (target / ".ravdo/lib/__pycache__/cli.pyc").write_bytes(b"old cache")
        (target / ".ravdo/notes.txt").write_text("mine\n")
        before = tree_bytes(target)
        done = self.init_here(target, "--allow-dirty")
        self.assertEqual(done.returncode, 1)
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
        wrapper = self.box.base / "refusing-backlog"
        wrapper.write_text(
            f'#!/bin/sh\ncase "$*" in *"Kickoff"*) exit 1 ;; esac\nexec "{FAKE_BACKLOG}" "$@"\n'
        )
        wrapper.chmod(0o755)
        self.box.env["RAVDO_BACKLOG_CLI"] = str(wrapper)
        done = self.install_ok(self.box.existing_repo())
        self.assertIn("skipped [HU-001]", done.stderr)
        self.assertNotIn("run the kickoff", done.stdout)
        self.assertIn("kickoff task was skipped", done.stdout)

    def test_only_the_kickoff_task_counts_as_a_skipped_kickoff(self):
        for refused, seeded in (("[HU-001]", False), ("[EN-001]", True), ("none", True)):
            with self.subTest(refused):

                def create(verb, payload, refused=refused):
                    if payload["title"].startswith(refused):
                        raise board_backend.BackendError("no")

                cfg = config.Config(self.box.base, config.DEFAULTS)
                with patch.object(board_backend, "resolve", return_value=Mock(call=create)):
                    warnings, kickoff = install.seed_tasks(cfg, existing=True)
                self.assertEqual(kickoff, seeded)
                self.assertEqual(len(warnings), int(refused != "none"))
                for warning in warnings:
                    self.assertIn(f"skipped {refused}", warning)

    def test_unknown_board_backend_is_refused_with_the_discovered_ones(self):
        target = self.box.base / "nowhere"
        target.mkdir()
        done = self.init_here(target, "--board-backend", "no-such-tracker")
        self.assertEqual(done.returncode, 1)
        self.assertIn("no-such-tracker", done.stderr)
        self.assertIn("discovered: backlog-md, cli-bridge", done.stderr)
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

    def test_each_block_file_is_named(self):
        for name in init.init_block_files(["claude", "codex"]):
            with self.subTest(name=name):
                (self.box.base / name).write_bytes(NOT_UTF8)
                self.assertTrue(init.block_problem(self.box.base).startswith(f"not UTF-8: {name};"))
                (self.box.base / name).unlink()
        self.assertEqual(init.block_problem(self.box.base), "")

    def test_init_outside_a_repo_names_every_bad_file_and_creates_no_repo(self):
        target = self.box.base / "plain"
        target.mkdir()
        for name in ("AGENTS.md", ".gitignore"):
            (target / name).write_bytes(NOT_UTF8)
        done = self.init_here(target)
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("not UTF-8: AGENTS.md, .gitignore;", done.stderr)
        self.assertEqual(sorted(p.name for p in target.iterdir()), [".gitignore", "AGENTS.md"])


# argv: signal name, "SIG_DFL" or "SIG_IGN", then the command that inherits that disposition.
WITH_DISPOSITION = (
    "import os, signal, sys\n"
    "signal.signal(getattr(signal, sys.argv[1]), getattr(signal, sys.argv[2]))\n"
    "os.execv(sys.argv[3], sys.argv[3:])\n"
)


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

    def test_the_installed_copy_carries_ravdos_license(self):
        target, _ = self.new_install("licensed")
        notice = (support.REPO / "LICENSE").read_bytes()
        self.assertEqual((target / ".ravdo" / "LICENSE").read_bytes(), notice)
        self.assertFalse((target / "LICENSE").exists())  # the project's own is the project's choice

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
        one, _ = self.new_install("one")
        two = self.box.base / "elsewhere" / "two"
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

    @support.slow
    def test_codex_only_writes_no_claude_files(self):
        target = self.box.base / "codexonly"
        self.install_ok(target, "--agents", "codex")
        self.assert_files(target, CODEX_ONLY, CLAUDE_ONLY)
        self.assertFalse((target / ".claude").exists())

    def test_the_files_written_follow_the_agents(self):
        both = CLAUDE_ONLY + CODEX_ONLY
        for agents, present in (
            (["claude"], CLAUDE_ONLY),
            (["codex"], CODEX_ONLY),
            (["claude", "codex"], both),
        ):
            with self.subTest(agents=agents):
                target = self.box.base / "-".join(agents)
                written = install.copy_framework(target, agents)
                project = config.merge(config.DEFAULTS, {"project": {"agents": agents}})
                written += init.apply_blocks(target, config.Config(target, project))
                self.assertEqual(sorted({*written} & {*both}), sorted(present))
                for rel in both:
                    self.assertEqual((target / rel).exists(), rel in present, rel)
                self.assertIn("AGENTS.md", written)
                self.assertFalse((target / ".codex").exists() or (target / ".claude").exists())
                listed = {rel for rel in lock.managed_files(target) if rel in both}
                self.assertEqual(listed, {rel for rel in present if rel.startswith(".ravdo/")})

    def test_local_prices_of_the_checkout_are_not_copied(self):
        checkout = self.box.base / "checkout/framework"
        (checkout / "data").mkdir(parents=True)
        for name in ("telemetry_prices.json", "telemetry_prices.local.json"):
            (checkout / "data" / name).write_text("{}\n")
        target = self.box.base / "priced"
        with patch.object(init, "FRAMEWORK", checkout):
            copied = install.copy_framework(target, ["claude"])
        self.assertEqual(copied, [".ravdo/data/telemetry_prices.json"])
        self.assertFalse((target / lock.LOCAL_PRICES).exists())

    @support.slow
    def test_codex_only_never_reads_an_existing_claude_md(self):
        target = self.box.existing_repo()
        (target / "CLAUDE.md").write_bytes(NOT_UTF8)
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", "Latin-1 file")
        self.install_ok(target, "--agents", "codex")
        self.assertEqual((target / "CLAUDE.md").read_bytes(), NOT_UTF8)
        self.assertNotIn("CLAUDE.md", self.committed(target))


class QuestionsTest(InstallTestCase):
    def planned(self, target, *flags):
        """The ravdo.toml and the credits file that init would write into `target`."""
        args = install.parse([str(target), "--yes", *flags])
        answers = init_questions.collect(target, args, [board_backend.DEFAULT])
        preset = presets.choose(answers.stack, args.preset, target)
        toml = tomllib.loads(install.config_text(answers, "main", preset))
        return toml, install.credits_text(answers)

    def test_yes_plans_the_defaults_and_the_detected_stack(self):
        target = self.box.base / "Rusty Gears"
        target.mkdir()
        (target / "Cargo.toml").write_text("")
        data, credits = self.planned(target)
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
        self.assertEqual(data["project"]["spelling"], "off")
        self.assertIn("# Credits", credits)

    def test_no_stack_marker_selects_the_generic_preset(self):
        data, _ = self.planned(self.box.base / "plain")
        self.assertEqual(data["project"]["stack"], "generic")
        self.assertNotIn("sh .ravdo/presets/rust/rust-tool test", data["commands"].values())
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
        self.assertIn("CREDITS.md", self.committed(target))

    def test_license_check_flag_turns_the_check_on(self):
        for flags, on in (((), False), (("--license-check", "yes"), True)):
            data, _ = self.planned(self.box.base / "checked", *flags)
            self.assertEqual(data["licensing"]["check"], on)

    def test_a_bad_flag_is_refused_before_any_write(self):
        target = self.box.base / "badpush"
        target.mkdir()
        done = self.box.install(target, "--push", "maybe")
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("push 'maybe' must be yes or no", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(list(target.iterdir()), [])
        for flag, value in (("--prefix", "a1"), ("--stack", "cobol")):
            with self.subTest(flag):
                done = self.init_here(target, flag, value)
                self.assertEqual(done.returncode, 1)
                self.assertIn(value, done.stderr)
                self.assertEqual(list(target.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
