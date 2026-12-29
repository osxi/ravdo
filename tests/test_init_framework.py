"""`ravdo init` pins the framework unless `--framework committed` is given (ADR-0011, RV-400).

The shared default install is the real command; the other tests run init in this process. Both use a
copy of this working tree that is committed and tagged as a release. No test uses the network or the
user's cache. The shared install fixtures of the other modules are committed ones; what a pin does
after the install is in test_framework_switch.py.
"""

import contextlib
import io
import os
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

import support
import upgrade_cases
from ravdo import config, init, install, pinned
from support import slow
from test_install import SUBJECT, InstallTestCase, Sandbox

VERSION = init.version()
TRACKED = sorted(pinned.TRACKED)
MISSING = "/nonexistent/ravdo"  # a source that has nothing


def run_init(box: Sandbox, source: Path, target: Path, *flags: str, **env):
    """`source`'s init in this process: (exit code, output, errors). A None in `env` unsets."""
    env = {k: v for k, v in {**box.env, **env}.items() if v is not None}
    out, err = io.StringIO(), io.StringIO()
    with (
        patch.dict(os.environ, env, clear=True),
        patch.object(init, "FRAMEWORK", source / "framework"),
        patch.object(init, "REPO", source),
        contextlib.redirect_stdout(out),
        contextlib.redirect_stderr(err),
    ):
        code = install.main([str(target), "--yes", *flags])
    return code, out.getvalue(), err.getvalue()


def release() -> Path:
    return upgrade_cases.source_template(VERSION, tag=True)


PRINTED = {}


def build(at: Path) -> None:
    """A default install in an existing repository, with the cache that its fetch filled."""
    box = Sandbox()
    app = box.existing_repo("app")
    box.env |= {"RAVDO_SOURCE": str(release()), "RAVDO_CACHE": str(at / "cache")}
    at.mkdir()
    done = box.run([str(release() / "framework/ravdo"), "init", str(app), "--yes"], box.base)
    assert done.returncode == 0, done.stdout + done.stderr
    PRINTED["install"] = (done.stdout, done.stderr)
    shutil.copytree(app, at / "app", symlinks=True)
    box.cleanup()


class Base(InstallTestCase):
    def setUp(self):
        super().setUp()
        self.cache = self.box.base / "cache"
        self.box.env |= {"RAVDO_CACHE": str(self.cache), "RAVDO_SOURCE": MISSING}

    def init(self, target: Path, *flags: str, source: Path | None = None, **env):
        return run_init(self.box, source or release(), target, *flags, **env)

    def installed(self) -> Path:
        """A copy of the default install, and its cache."""
        made = support.template(("default install",), build)
        shutil.copytree(made / "cache", self.cache)
        shutil.copytree(made / "app", self.box.base / "app", symlinks=True)
        return self.box.base / "app"

    def tracked(self, target: Path, *paths: str) -> list[str]:
        return self.box.git(target, "ls-files", "--", *paths).splitlines()


class DefaultTest(Base):
    def test_git_tracks_three_files_of_the_framework(self):
        app = self.installed()
        self.assertEqual(self.commits(app), [SUBJECT, "First commit"])
        self.assertEqual(self.tracked(app, ".ravdo"), TRACKED)
        self.assertEqual(self.box.git(app, "status", "--porcelain", "-uall"), "")
        self.assertLessEqual(len(self.tracked(app)), 20)
        self.assertEqual(self.tracked(app, ".ravdo-plugins"), [])
        self.assertFalse((app / ".ravdo-plugins").exists())
        self.assertTrue((app / ".ravdo/docs/process/kickoff.md").is_file())
        out, err = PRINTED["install"]
        self.assertIn(f"fetching ravdo v{VERSION} from {release()}", err)
        self.assertIn("tracks 3 files in .ravdo/", out)
        self.assertIn("framework commit", out)

    @slow
    def test_check_a_second_clone_and_the_way_back(self):
        app = self.installed()
        done = self.box.ravdo(app, "check")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("framework: clean", done.stdout)
        doctor = self.box.ravdo(app, "doctor", "--offline")
        self.assertEqual(doctor.returncode, 0, doctor.stdout + doctor.stderr)
        clone = self.box.base / "clone"  # the source is missing, so this is the cache
        self.box.git(self.box.base, "clone", "-q", str(app), str(clone))
        self.assertEqual(self.box.ravdo(clone, "version").stdout.strip(), VERSION)
        done = self.box.ravdo(app, "framework", "commit")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        other = self.box.base / "committed/app"
        other.parent.mkdir()
        self.box.existing_repo("committed/app")
        code, _, err = self.init(other, "--framework", "committed")
        self.assertEqual((code, err), (0, ""))
        trees = [self.box.git(at, "rev-parse", "HEAD^{tree}") for at in (app, other)]
        self.assertEqual(*trees)

    @slow
    def test_a_refused_commit_leaves_no_trace_in_git_either(self):
        app = self.box.existing_repo("app")
        hook = app / ".git/hooks/pre-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        kept = [app / ".git/config", app / ".git/info/exclude"]
        before = [path.read_bytes() for path in kept]
        # Without a named source the checkout itself is one, which the install stores in the config.
        code, _, err = self.init(app, RAVDO_SOURCE=None)
        self.assertEqual(code, 1)
        self.assertIn("removed what this init wrote", err)
        self.assertEqual([path.read_bytes() for path in kept], before)
        self.assertEqual(self.box.git(app, "status", "--porcelain", "--ignored"), "")
        self.assertFalse((app / ".ravdo").exists())
        hook.unlink()
        code, out, err = self.init(app, RAVDO_SOURCE=None)
        self.assertEqual(code, 0, err)
        self.assertNotIn("fetching", err)  # the first try filled the cache
        self.assertIn("ravdo.source", out)
        self.assertEqual(
            self.box.git(app, "config", "--local", "ravdo.source").strip(), str(release())
        )

    @slow
    def test_a_failure_after_the_commit_keeps_the_pin(self):
        app = self.box.existing_repo("app")
        hook = app / ".git/hooks/post-commit"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\ntouch "$(git rev-parse --git-dir)/index.lock"\n')
        hook.chmod(0o755)
        code, _, err = self.init(app, RAVDO_SOURCE=str(release()))
        self.assertEqual(code, 1)
        self.assertIn("the install commit was made and is kept", err)
        held = self.box.git(app, "ls-tree", "-r", "--name-only", "HEAD", ".ravdo").splitlines()
        self.assertEqual(sorted(held), TRACKED)
        self.assertTrue((app / ".ravdo/pin.json").is_file())
        (app / ".git/index.lock").unlink()
        command = next(x for x in err.splitlines() if x.startswith("  git "))
        self.assertEqual(self.box.run(["sh", "-c", command], self.box.base).returncode, 0)
        self.assertEqual(self.box.git(app, "status", "--porcelain"), "")


class RefusedTest(Base):
    def test_without_the_cache_and_the_source_nothing_is_written(self):
        target = self.box.base / "app"
        code, _, err = self.init(target)
        self.assertEqual(code, 1)
        self.assertIn(f"fetching ravdo v{VERSION} from {MISSING}", err)
        self.assertIn("cannot be fetched", err)
        self.assertIn("--framework committed", err)
        self.assertIn("RAVDO_SOURCE", err)
        self.assertIn(f"checkout v{VERSION}", err)
        self.assertFalse(target.exists())
        self.assertFalse(self.cache.exists())

    def test_a_cache_that_cannot_be_used_names_the_way_out_too(self):
        target = self.box.base / "app"
        code, _, err = self.init(target, RAVDO_CACHE="relative")
        self.assertEqual(code, 1)
        self.assertIn("RAVDO_CACHE must be an absolute path", err)
        self.assertIn("--framework committed", err)
        self.assertFalse(target.exists())

    def test_a_separate_workflow_cannot_have_a_committed_framework(self):
        target, workflow = self.box.base / "app", self.box.base / "workflow"
        flags = ("--framework", "committed", "--workflow", str(workflow))
        code, _, err = self.init(target, *flags)
        self.assertEqual(code, 1)
        self.assertIn("always pins", err)
        self.assertNotIn("fetching", err)
        self.assertFalse(target.exists())
        code, _, err = self.init(target, "--workflow", str(workflow))
        self.assertEqual(code, 1)
        self.assertIn("cannot be fetched", err)
        self.assertNotIn("--framework committed", err)  # it would be refused


class CacheTest(Base):
    """The cache also holds commits that are no release, and does not say which is which."""

    def cached(self, source: Path) -> dict | None:
        with patch.dict(os.environ, self.box.env, clear=True):
            return pinned.cached_release(source, VERSION)

    def test_a_cached_tree_is_the_release_only_when_the_checkouts_tag_has_it(self):
        source = self.box.base / "source"
        shutil.copytree(release(), source, symlinks=True)
        self.assertIsNone(self.cached(source))  # nothing cached
        with patch.dict(os.environ, self.box.env, clear=True):
            kept = pinned.entry.keep(source / "framework")
        self.assertEqual(self.cached(source), {"version": VERSION, "sha256": kept.name})
        path = source / "framework/lib/ravdo/versions.py"
        path.write_text(path.read_text() + "# newer than the release\n")
        with patch.dict(os.environ, self.box.env, clear=True):
            pinned.entry.keep(source / "framework")
        self.assertIsNone(self.cached(source))  # not committed
        self.box.git(source, "commit", "-qam", "After the release")
        self.assertIsNone(self.cached(source))
        self.box.git(source, "tag", "-d", f"v{VERSION}")
        self.assertIsNone(self.cached(source))
        shutil.rmtree(source / ".git")
        self.assertIsNone(self.cached(source))


class PluginsReadmeTest(unittest.TestCase):
    def test_only_a_project_with_a_plugin_gets_it(self):
        root = support.mkdtemp()
        cfg = config.Config(root, config.DEFAULTS)
        folder = root / ".ravdo-plugins"
        self.assertEqual(install.plugins_readme(cfg), [])
        self.assertFalse(folder.exists())
        folder.mkdir()
        (folder / "notes.txt").write_text("mine\n")
        self.assertEqual(install.plugins_readme(cfg), [])
        (folder / "ravdo-hello").write_text("#!/bin/sh\n")
        self.assertEqual(install.plugins_readme(cfg), [".ravdo-plugins/README.md"])
        self.assertIn("Project plugins", (folder / "README.md").read_text())
        self.assertEqual(install.plugins_readme(cfg), [])  # it is the project's now


class EntryDocsTest(unittest.TestCase):
    def test_both_say_to_run_doctor_before_opening_a_framework_file(self):
        for name in ("agents.md", "claude.md"):
            text = " ".join(init.template(name).split())
            with self.subTest(name):
                self.assertIn("`.ravdo/ravdo doctor` before you open a file in `.ravdo/`", text)


if __name__ == "__main__":
    unittest.main()
