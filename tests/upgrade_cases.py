"""What the upgrade tests share: releases, installed projects and the two sides of an upgrade.

Everything expensive is built once per test module and copied (RV-337). `UpgradeTestCase.upgrade`
is the real command: the project's own `.ravdo/ravdo`, which hands over to the target release.
`upgrade_to` and `upgrade_from` run one side of that in this process, for what that side decides
before it changes anything.
"""

import json
import re
import shutil
from pathlib import Path

import support
from ravdo import config, upgrade
from test_install import COMMITTED, InstallTestCase, Sandbox, tree_bytes

MIGRATION = """VERSION = "0.1.1"


def apply(project):
    runs = project / "reports" / "migration-runs.log"
    runs.parent.mkdir(exist_ok=True)
    with runs.open("a") as fh:
        fh.write("0001\\n")
    marker = project / "docs" / "migrated.txt"
    if not marker.exists():
        marker.write_text("migrated by 0001\\n")
"""
CHANGELOG = (
    "# Changelog\n\n## 0.1.1\n\n- Fixture release with one migration.\n\n## 0.1.0\n\n- First.\n"
)
# Signals the upgrade when .git/signal names a signal and who gets it (this process runs the target
# release; its parent is the installed side that handed over).
SIGNALING_MIGRATION = """import os
import signal
import time

VERSION = "0.1.1"


def apply(project):
    (project / "docs" / "migrated.txt").write_text("migrated by 0001\\n")
    order = project / ".git" / "signal"
    if order.is_file():
        name, *receivers = order.read_text().split()
        for who in receivers:
            os.kill(os.getppid() if who == "parent" else os.getpid(), getattr(signal, name))
        time.sleep(5)
"""
PRICES = ".ravdo/data/telemetry_prices.local.json"
BLOCK = re.compile(r"(<!-- ravdo:begin -->|# ravdo:begin).*?(<!-- ravdo:end -->|# ravdo:end)", re.S)
DROPPED = "framework/examples/board/shell-board"
ADDED = "framework/docs/process/new-in-0.1.1.md"


def files(target: Path) -> dict[str, bytes]:
    """tree_bytes without directories: git tracks none, and its clean also removes empty ones. Nor
    Python's caches: an upgrade replaces .ravdo/, and git ignores them."""
    return {
        path: data
        for path, data in tree_bytes(target).items()
        if data is not None and "/__pycache__/" not in path
    }


def copy_tree(src: Path, dest: Path) -> Path:
    shutil.copytree(src, dest, symlinks=True)
    return dest


def source_template(version: str, migration: bool = False, tag: bool = False) -> Path:
    """A ravdo checkout (framework/ and scaffold/) at `version`, built once."""

    def build(src):
        for part in ("framework", "scaffold"):
            skip = shutil.ignore_patterns("__pycache__", "*.pyc")
            shutil.copytree(support.REPO / part, src / part, symlinks=True, ignore=skip)
        (src / "framework" / "VERSION").write_text(version + "\n")
        if migration:
            (src / "framework" / "migrations").mkdir(exist_ok=True)
            (src / "framework" / "migrations" / "0001_fixture.py").write_text(MIGRATION)
            (src / "framework" / "CHANGELOG.md").write_text(CHANGELOG)
            (src / DROPPED).unlink()
            (src / ADDED).write_text("# New in 0.1.1\n")
        if tag:
            box = Sandbox()  # its git identity, for the tagged commit
            box.git(src, "init", "-q")
            box.git(src, "add", "-A")
            box.git(src, "commit", "-q", "-m", f"Release v{version}")
            box.git(src, "tag", f"v{version}")
            box.cleanup()
            with (src / ".git/info/exclude").open("a") as fh:
                fh.write("__pycache__/\n")
        support.precompile(src / "framework")

    return support.template(("source", version, migration, tag), build)


def project_template(*flags: str, existing: bool = True) -> Path:
    """A project that the 0.1.0 checkout's `init` ran in, a new directory or an existing repo."""

    def build(path):
        box = Sandbox()
        target = box.existing_repo("project") if existing else box.base / "project"
        done = box.run(
            [
                str(source_template("0.1.0") / "framework" / "ravdo"),
                "init",
                str(target),
                *COMMITTED,
                *flags,
            ],
            box.base,
        )
        assert done.returncode == 0, done.stdout + done.stderr
        support.precompile(target / ".ravdo")
        shutil.copytree(target, path, symlinks=True)
        box.cleanup()

    return support.template(("init", flags, existing), build)


class UpgradeTestCase(InstallTestCase):
    def source(self, version, *, migration=False, tag=False):
        """A ravdo checkout at `version`, a copy of the one built once, to change freely."""
        return copy_tree(source_template(version, migration, tag), self.box.base / f"src-{version}")

    def init_old(self, name, *flags, existing=True):
        """A copy, named `name`, of the project that the 0.1.0 checkout's `init` made."""
        return copy_tree(project_template(*flags, existing=existing), self.box.base / name)

    def installed(self):
        """An existing repo with ravdo v0.1.0 installed from a fixture checkout."""
        return self.init_old("existing", "--yes")

    def upgrade(self, target, *args, ok=True):
        done = self.box.ravdo(target, "upgrade", *args)
        if ok is not None:
            self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
        return done

    def upgrade_to(self, release, target, *args):
        """What the target release at `release` does once it is handed `target`."""
        return self.box.here(
            lambda: upgrade.main(config.load(target), list(args)), release / "framework"
        )

    def upgrade_from(self, target, *args):
        """What the ravdo installed in `target` does up to the hand-over."""
        return self.box.here(
            lambda: upgrade.main(config.load(target), list(args)), target / ".ravdo"
        )

    def assert_refused(self, done, *messages):
        """Exit status 1, and `messages` as errors with nothing on stdout."""
        self.assertEqual((done.returncode, done.stdout), (1, ""), done.stderr)
        for message in messages:
            self.assertIn(message, done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def set_agents(self, target, *agents):
        """Change [project] agents, without a commit."""
        toml = target / "ravdo.toml"
        line = f"agents = {json.dumps(agents)}"
        text, count = re.subn(r"(?m)^agents = .*$", line, toml.read_text())
        self.assertEqual(count, 1)
        toml.write_text(text)

    def commit_all(self, target, message="Project change"):
        self.box.git(target, "add", "-A")
        self.box.git(target, "commit", "-q", "-m", message)

    def track_links(self, root):
        """Commit a record link, as v0.5.1 did, and a real file beside it."""
        link = "backlog/decisions/decision-adr-1 - A.md"
        mine = "backlog/decisions/decision-1 - mine.md"
        (root / link).parent.mkdir(parents=True, exist_ok=True)
        (root / link).symlink_to("../../docs/records/README.md")
        (root / mine).write_text("mine\n")
        self.commit_all(root, "As v0.5.1 left it")
        return link, mine

    def snapshot_project(self, target):
        """Tracked project bytes, with .ravdo/ and the managed block bodies left out."""
        out = {}
        for rel in self.box.git(target, "ls-files").splitlines():
            if rel.startswith(".ravdo/"):
                continue
            data = (target / rel).read_bytes()
            if rel in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
                data = BLOCK.sub("BLOCK", data.decode()).encode()
            out[rel] = data
        return out

    def lock(self, target):
        return json.loads((target / ".ravdo" / "lock.json").read_text())
