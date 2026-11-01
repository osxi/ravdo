"""Migration runner, changelog reader, version compare and the ravdo.toml shape check."""

import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import changelog, config_shape, migrations, versions

MIGRATION = """VERSION = "{version}"


def apply(project):
    with (project / "applied.log").open("a") as fh:
        fh.write("{name}\\n")
"""

CHANGELOG = """# Changelog

## 0.3.0
- Added `extra.key` to ravdo.toml.

## 0.2.0
- Second.

## 0.1.0
- First.
"""


def make_project(files: dict[str, str]) -> Path:
    project = Path(tempfile.mkdtemp())
    folder = project / ".ravdo" / "migrations"
    folder.mkdir(parents=True)
    for name, version in files.items():
        (folder / f"{name}.py").write_text(MIGRATION.format(version=version, name=name))
    return project


class VersionTests(unittest.TestCase):
    def test_compare_is_numeric(self):
        self.assertLess(versions.compare("0.9.0", "0.10.0"), 0)
        self.assertEqual(versions.compare("1.0.0", "1.0.0"), 0)
        self.assertGreater(versions.compare("1.2.0", "1.1.9"), 0)

    def test_invalid_version_raises(self):
        with self.assertRaises(ValueError):
            versions.parse("1.x")


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.project = make_project(
            {"0002_second": "0.2.0", "0001_first": "0.1.0", "0003_third": "0.3.0"}
        )
        self.root = self.project / ".ravdo"

    def ids(self, old, new):
        return [m.id for m in migrations.pending(self.root, old, new)]

    def test_pending_is_ordered_and_bounded(self):
        self.assertEqual(self.ids("0.0.1", "0.3.0"), ["0001_first", "0002_second", "0003_third"])
        self.assertEqual(
            self.ids("0.1.0", "0.2.0"), ["0002_second"]
        )  # old exclusive, new inclusive

    def test_nothing_pending_when_equal_or_no_folder(self):
        self.assertEqual(self.ids("0.3.0", "0.3.0"), [])
        self.assertEqual(migrations.pending(Path(tempfile.mkdtemp()), "0.0.1", "9.0.0"), [])

    def test_run_applies_in_order_once_and_rerun_is_noop(self):
        applied = migrations.run(self.project, "0.0.1", "0.2.0")
        self.assertEqual(applied, ["0001_first", "0002_second"])
        log = (self.project / "applied.log").read_text().split()
        self.assertEqual(log, ["0001_first", "0002_second"])
        self.assertEqual(migrations.run(self.project, "0.2.0", "0.2.0"), [])
        self.assertEqual((self.project / "applied.log").read_text().split(), log)
        self.assertEqual(migrations.run(self.project, "0.2.0", "0.3.0"), ["0003_third"])

    def test_same_version_orders_by_file_name(self):
        project = make_project({"0002_b": "0.1.0", "0001_a": "0.1.0"})
        self.assertEqual(migrations.run(project, "0.0.1", "0.1.0"), ["0001_a", "0002_b"])


class ChangelogTests(unittest.TestCase):
    def test_entries_newest_first_between_versions(self):
        got = changelog.entries(CHANGELOG, "0.1.0", "0.3.0")
        self.assertEqual(len(got), 2)
        self.assertTrue(got[0].startswith("## 0.3.0") and "extra.key" in got[0])
        self.assertTrue(got[1].startswith("## 0.2.0"))
        self.assertNotIn("First", "".join(got))

    def test_bounds_and_empty(self):
        self.assertEqual(len(changelog.entries(CHANGELOG, "0.0.1", "0.2.0")), 2)
        self.assertEqual(changelog.entries(CHANGELOG, "0.3.0", "0.3.0"), [])
        self.assertEqual(changelog.entries("", "0.0.1", "1.0.0"), [])

    def test_bracketed_dated_heading(self):
        text = "## [0.2.0] - 2026-11-01\n- x\n\n## 0.1.0\n- y\n"
        self.assertEqual(
            changelog.entries(text, "0.1.0", "0.2.0"), ["## [0.2.0] - 2026-11-01\n- x"]
        )


class ShapeTests(unittest.TestCase):
    SNAP = {"version": "0.1.0", "keys": ["a.b", "a.c"]}

    def test_shape_lists_dotted_keys_and_keeps_free_tables_as_leaves(self):
        shape = config_shape.shape({"a": {"b": 1, "c": {}}, "d": []})
        self.assertEqual(shape, ["a.b", "a.c", "d"])

    def test_unchanged_shape_passes(self):
        self.assertEqual(config_shape.problems({"a": {"b": 1, "c": 2}}, self.SNAP, [], ""), [])

    def test_change_without_migration_or_changelog_fails(self):
        out = config_shape.problems({"a": {"b": 1, "c": 2, "n": 3}}, self.SNAP, [], "")
        self.assertEqual(len(out), 2)
        self.assertIn("a.n", " ".join(out))

    def test_change_with_migration_and_changelog_line_passes(self):
        defaults = {"a": {"b": 1, "c": 2, "n": 3}}
        text = "## 0.2.0\n- Added `a.n`.\n\n## 0.1.0\n- first\n"
        self.assertEqual(config_shape.problems(defaults, self.SNAP, ["0.2.0"], text), [])

    def test_changelog_must_name_the_key(self):
        defaults = {"a": {"b": 1, "c": 2, "n": 3}}
        out = config_shape.problems(defaults, self.SNAP, ["0.2.0"], "## 0.2.0\n- something\n")
        self.assertEqual(len(out), 1)

    def test_migration_not_after_snapshot_does_not_count(self):
        out = config_shape.problems({"a": {"b": 1}}, self.SNAP, ["0.1.0"], "## 0.1.0\n- a.c\n")
        self.assertTrue(any("migration" in p for p in out))

    def test_repo_snapshot_matches_defaults(self):
        self.assertEqual(config_shape.check_repo(support.REPO / "framework"), [])


if __name__ == "__main__":
    unittest.main()
