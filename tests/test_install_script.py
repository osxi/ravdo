"""install.sh: refuses clearly on an old Python or a missing git, otherwise runs `ravdo init`."""

import os
import shutil
import stat
import subprocess
import sys
import unittest

import support
from ravdo import init
from test_install import COMMITTED

SCRIPT = support.REPO / "install.sh"
GITCONFIG = (
    "[user]\n\tname = ravdo test\n\temail = test@example.com\n[init]\n\tdefaultBranch = main\n"
)


def fake(path, body):
    path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    path.chmod(0o755)
    return path


class InstallScriptTest(unittest.TestCase):
    def setUp(self):
        self.base = support.mkdtemp(prefix="ravdo-script-")
        self.bin = self.base / "bin"
        self.bin.mkdir()
        (self.base / "gitconfig").write_text(GITCONFIG, encoding="utf-8")

    def run_script(
        self, *args, path=None, extra_env=None, cwd=None, shell="/bin/sh", script=SCRIPT
    ):
        """Run install.sh under `shell` (default /bin/sh); `path` replaces PATH (None keeps it)."""
        env = {
            k: v for k, v in os.environ.items() if not k.startswith(("RAVDO_", "GIT_", "PYTHON"))
        }
        env.update(GIT_CONFIG_GLOBAL=str(self.base / "gitconfig"), GIT_CONFIG_NOSYSTEM="1")
        env.update(support.SHARE_OFF)
        env.update(support.NO_MAINTENANCE)
        env.update(RAVDO_BACKLOG_CLI=str(support.REPO / "tests" / "fixtures" / "fake-backlog"))
        if path is not None:
            env["PATH"] = path
        env.update(extra_env or {})
        return subprocess.run(
            [shell, str(script), *args],
            cwd=cwd or self.base,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def good_python(self, name="python3"):
        return fake(self.bin / name, "exit 0\n")

    def old_python(self, version="3.9.6", name="python3"):
        return fake(self.bin / name, f'case "$*" in *sys.exit*) exit 1;; esac\necho {version}\n')

    def test_the_script_is_an_executable_posix_sh_file(self):
        self.assertTrue(SCRIPT.is_file())
        self.assertTrue(SCRIPT.stat().st_mode & stat.S_IXUSR, "install.sh must be executable")
        self.assertEqual(SCRIPT.read_text(encoding="utf-8").splitlines()[0], "#!/bin/sh")

    def test_the_guide_points_at_it(self):
        guide = (support.REPO / "docs/guide.md").read_text(encoding="utf-8")
        self.assertIn("ravdo/install.sh", guide)

    def test_an_old_python_is_refused_naming_the_version(self):
        self.old_python()
        fake(self.bin / "git", "exit 0\n")
        out = self.run_script("target", path=str(self.bin))
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("Python 3.11+ is required", out.stderr)
        self.assertIn("python3 is 3.9.6", out.stderr)
        self.assertFalse((self.base / "target").exists())

    def test_no_python_at_all_is_refused(self):
        fake(self.bin / "git", "exit 0\n")
        out = self.run_script("target", path=str(self.bin))
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("Python 3.11+ is required", out.stderr)
        self.assertIn("no python3 was found", out.stderr)

    def test_a_newer_python_further_down_the_list_is_used(self):
        self.old_python()
        self.good_python("python3.12")
        out = self.run_script("target", path=str(self.bin))
        self.assertNotIn("Python 3.11+ is required", out.stderr)

    def test_missing_git_is_refused(self):
        self.good_python()
        out = self.run_script("target", path=str(self.bin))
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("git is required", out.stderr)
        self.assertFalse((self.base / "target").exists())

    def test_every_problem_is_listed_at_once(self):
        self.old_python()
        out = self.run_script("target", path=str(self.bin))
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("Python 3.11+ is required", out.stderr)
        self.assertIn("git is required", out.stderr)

    def test_an_explicit_python_that_is_too_old_is_not_replaced_silently(self):
        old = self.old_python("3.8.1", name="old-python")
        self.good_python()
        fake(self.bin / "git", "exit 0\n")
        out = self.run_script("target", path=str(self.bin), extra_env={"PYTHON": str(old)})
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("is 3.8.1", out.stderr)

    def test_a_symlink_chain_reaches_init_in_the_real_checkout_with_the_arguments(self):
        # The interpreter is a stand-in, so nothing is installed; the real runs are slow.
        real = self.bin / "real"
        real.mkdir()
        os.symlink(SCRIPT, real / "install.sh")
        os.symlink(os.path.join("real", "install.sh"), self.bin / "x")
        python = fake(self.bin / "python3", '[ "$1" = -c ] || printf "%s\\n" "$@"\n')
        out = self.run_script(
            "demo", "--name", "two words", extra_env={"PYTHON": str(python)}, script=self.bin / "x"
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        command = str(support.REPO / "framework" / "ravdo")
        self.assertEqual(out.stdout.splitlines(), [command, "init", "demo", "--name", "two words"])

    @support.slow
    def test_otherwise_it_runs_init_with_the_arguments(self):
        target = self.base / "demo"
        out = self.run_script(
            str(target), "--yes", *COMMITTED, "--name", "demo", extra_env={"PYTHON": sys.executable}
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue((target / ".ravdo" / "ravdo").is_file())
        log = subprocess.run(
            ["git", "-C", str(target), "log", "--format=%s"],
            capture_output=True,
            text=True,
            check=True,
            env={**os.environ, "GIT_CONFIG_GLOBAL": str(self.base / "gitconfig")},
        ).stdout
        self.assertIn(f"Install ravdo v{init.version()}", log)

    @support.slow
    def test_it_installs_into_the_current_directory_by_default(self):
        target = self.base / "here"
        target.mkdir()
        out = self.run_script("--yes", *COMMITTED, extra_env={"PYTHON": sys.executable}, cwd=target)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue((target / "ravdo.toml").is_file())

    @support.slow
    def test_a_symlinked_invocation_installs_from_the_real_checkout(self):
        link = self.bin / "x"
        os.symlink(SCRIPT, link)
        target = self.base / "linked"
        out = self.run_script(
            str(target), "--yes", *COMMITTED, extra_env={"PYTHON": sys.executable}, script=link
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue((target / ".ravdo" / "ravdo").is_file())

    @support.slow
    def test_a_relative_symlink_chain_is_followed_to_the_real_checkout(self):
        real = self.bin / "real"
        real.mkdir()
        os.symlink(SCRIPT, real / "install.sh")
        os.symlink(os.path.join("real", "install.sh"), self.bin / "x")
        target = self.base / "chained"
        out = self.run_script(
            str(target),
            "--yes",
            *COMMITTED,
            extra_env={"PYTHON": sys.executable},
            script=self.bin / "x",
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue((target / ".ravdo" / "ravdo").is_file())

    @support.slow
    @unittest.skipUnless(shutil.which("dash"), "dash is not installed")
    def test_the_install_runs_under_dash(self):
        out = self.run_script(
            str(self.base / "dashed"),
            "--yes",
            *COMMITTED,
            extra_env={"PYTHON": sys.executable},
            shell=shutil.which("dash"),
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue((self.base / "dashed" / ".ravdo" / "ravdo").is_file())

    @unittest.skipUnless(shutil.which("dash"), "dash is not installed")
    def test_the_refusal_runs_under_dash(self):
        self.old_python()
        fake(self.bin / "git", "exit 0\n")
        out = self.run_script("target", path=str(self.bin), shell=shutil.which("dash"))
        self.assertEqual(out.returncode, 1, out.stdout + out.stderr)
        self.assertIn("Python 3.11+ is required", out.stderr)

    @support.slow
    def test_it_works_when_started_from_another_directory_by_relative_path(self):
        target = self.base / "rel"
        out = subprocess.run(
            ["/bin/sh", os.path.relpath(SCRIPT, self.base), str(target), "--yes", *COMMITTED],
            cwd=self.base,
            env={
                **os.environ,
                "PYTHON": sys.executable,
                "GIT_CONFIG_GLOBAL": str(self.base / "gitconfig"),
                "RAVDO_BACKLOG_CLI": str(support.REPO / "tests" / "fixtures" / "fake-backlog"),
            },
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)


if __name__ == "__main__":
    unittest.main()
