import contextlib
import io
import subprocess
import unittest
from pathlib import Path

import support
from ravdo import config, init, install, records
from test_install import denied_read, tree_bytes


def fake_repo() -> Path:
    """A copy-free stand-in for the ravdo repo: framework/VERSION plus ravdo.toml in self mode."""
    root = support.mkdtemp()
    (root / "framework").mkdir()
    (root / "framework/VERSION").write_text(init.version() + "\n")
    (root / "ravdo.toml").write_text(
        '[ravdo]\nmode = "self"\n[project]\nname = "demo"\nprefix = "dm"\n'
    )
    return root


class InitSelfTest(unittest.TestCase):
    def init(self, root):
        with contextlib.redirect_stdout(io.StringIO()):
            return init.init_self(root)

    def test_sets_up_symlink_blocks_and_scaffold_without_overwriting(self):
        root = fake_repo()
        (root / "AGENTS.md").write_text("# mine\n")
        self.assertEqual(self.init(root), 0)
        self.assertEqual((root / ".ravdo").readlink(), Path("framework"))
        agents = (root / "AGENTS.md").read_text()
        self.assertTrue(agents.startswith("# mine\n"))
        self.assertIn("DM-N", agents)  # prefix rendered
        self.assertIn(f"managed by ravdo {init.version()}", agents)  # the running framework
        self.assertTrue((root / "docs/process/charter.md").exists())
        self.assertIn('task_prefix: "dm"', (root / "backlog/config.yml").read_text())
        self.assertEqual(records.validate(root), [])
        before = (root / "docs/process/charter.md").read_text()
        (root / "docs/process/charter.md").write_text(before + "edited\n")
        self.assertEqual(self.init(root), 0)  # idempotent; project files untouched
        self.assertTrue((root / "docs/process/charter.md").read_text().endswith("edited\n"))

    def test_refuses_outside_the_ravdo_repo_and_without_self_mode(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(init.init_self(support.mkdtemp()), 1)
            root = fake_repo()
            (root / "ravdo.toml").write_text('[project]\nname = "x"\n')
            self.assertEqual(init.init_self(root), 1)

    def test_names_a_block_file_that_is_not_utf8_and_writes_nothing(self):
        root = fake_repo()
        (root / ".gitignore").write_bytes(b"caf\xe9\n")
        before = sorted(p.name for p in root.iterdir())
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(self.init(root), 1)
        self.assertIn("not UTF-8: .gitignore;", err.getvalue())
        self.assertEqual(sorted(p.name for p in root.iterdir()), before)

    def test_init_self_flag_routes_to_self_mode(self):
        root = fake_repo()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(install.main([str(root), "--self"]), 0)
        self.assertEqual((root / ".ravdo").readlink(), Path("framework"))

    def test_unreadable_block_is_named_before_the_symlink_is_created(self):
        for directory in (True, False):
            with self.subTest(directory=directory):
                root = fake_repo()
                path = root / "AGENTS.md"
                if directory:
                    path.mkdir()
                else:
                    path.write_text("keep\n")
                before = tree_bytes(root)
                err = io.StringIO()
                denied = contextlib.nullcontext() if directory else denied_read(path)
                with denied, contextlib.redirect_stderr(err):
                    self.assertEqual(self.init(root), 1)
                self.assertIn("cannot read: AGENTS.md;", err.getvalue())
                self.assertEqual(tree_bytes(root), before)
                self.assertFalse((root / ".ravdo").is_symlink())


class RepoIsSelfHostedTest(unittest.TestCase):
    def test_the_repo_config_is_self_mode_and_loads(self):
        cfg = config.load(support.REPO)
        self.assertTrue(cfg.is_self)
        self.assertEqual(cfg.prefix, "RV")
        self.assertEqual(
            (support.REPO / ".ravdo").resolve(), (support.REPO / "framework").resolve()
        )

    def test_the_cli_runs_from_the_ravdo_symlink(self):
        out = subprocess.run(
            [str(support.REPO / ".ravdo" / "ravdo"), "version"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(out.stdout.strip(), init.version())


if __name__ == "__main__":
    unittest.main()
