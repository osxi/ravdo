"""Config-driven wording and file-size gates, including their CLI/check wiring."""

import contextlib
import io
import unittest

import support  # noqa: F401
from ravdo import dispatch
from test_check import project, run


def call(cfg, command):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        rc = dispatch.dispatch(command, [], cfg)
    return rc, out.getvalue()


class SpellingTest(unittest.TestCase):
    def project(self, extra=""):
        return project('[project]\nspelling = "en-US"\n[check]\njobs = []\n' + extra)

    def write(self, cfg, rel, body):
        path = cfg.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def test_matching_reports_word_line_and_us_replacement(self):
        cfg = self.project()
        self.write(
            cfg,
            "src/view.py",
            "# clean\nCOLOUR = 'colours'\nfavourite_colour = 1\n",  # spelling-ok
        )  # spelling-ok
        rc, out = call(cfg, "spelling")
        self.assertEqual(rc, 1, out)
        self.assertIn("src/view.py:2: COLOUR -> color", out)  # spelling-ok
        self.assertIn("src/view.py:2: colours -> colors", out)  # spelling-ok
        self.assertIn("src/view.py:3: favourite -> favorite", out)  # spelling-ok

    def test_whole_words_us_words_and_line_exemption(self):
        cfg = self.project()
        self.write(
            cfg, "src/view.py", "color = 'colorful discolouration analyses'\n# colour spelling-ok\n"
        )  # spelling-ok
        self.assertEqual(call(cfg, "spelling")[0], 0)

    def test_scanning_a_directory_does_not_include_a_sibling_prefix(self):
        cfg = self.project('[spelling]\nscan_dirs = ["src"]\n')
        self.write(cfg, "src-other/view.md", "colour\n")  # spelling-ok
        self.assertEqual(call(cfg, "spelling")[0], 0)

    def test_file_name_check_and_directory_scope(self):
        cfg = self.project('[spelling]\nscan_dirs = ["src"]\n')
        self.write(cfg, "src/colour-picker.py", "color\n")  # spelling-ok
        self.write(cfg, "other/view.md", "colour\n")  # spelling-ok
        rc, out = call(cfg, "spelling")
        self.assertEqual(rc, 1, out)
        self.assertIn("src/colour-picker.py:0: colour -> color (file name)", out)  # spelling-ok
        self.assertNotIn("other/view.md", out)

    def test_records_backlog_ignored_files_binary_and_symlinks_are_exempt(self):
        cfg = self.project()
        for rel in (
            "docs/records/cir/colour.md",  # spelling-ok
            "backlog/tasks/colour.md",  # spelling-ok
            "reports/colour.md",  # spelling-ok
        ):  # spelling-ok
            self.write(cfg, rel, "colour\n")  # spelling-ok
        self.write(cfg, ".gitignore", "reports/\n")
        (cfg.root / "binary.dat").write_bytes(b"\xff\x00")
        (cfg.root / "linked.md").symlink_to(cfg.root / "backlog/tasks/colour.md")  # spelling-ok
        self.assertEqual(call(cfg, "spelling")[0], 0)

    def test_check_only_runs_spelling_when_enabled(self):
        cfg = self.project()
        self.write(cfg, "view.md", "colour\n")  # spelling-ok
        self.assertIn("FAILED: spelling", run(cfg)[1])
        cfg.data["project"]["spelling"] = "off"
        rc, out = run(cfg)
        self.assertEqual(rc, 0, out)
        self.assertNotIn("== spelling", out)
        self.assertEqual(call(cfg, "spelling")[0], 0)


class HotspotsTest(unittest.TestCase):
    def test_budget_boundary_and_failure_message_inside_check(self):
        cfg = project('[check]\njobs = []\n[hotspots.files]\n"src.py" = 2\n')
        path = cfg.root / "src.py"
        path.write_text("one\ntwo\n")
        self.assertEqual(call(cfg, "hotspots")[0], 0)
        path.write_text("one\ntwo\nthree")
        rc, out = call(cfg, "hotspots")
        self.assertEqual(rc, 1, out)
        self.assertIn("src.py: 3 lines exceeds budget 2", out)
        self.assertIn("FAILED: hotspots", run(cfg)[1])

    def test_missing_file_fails_clearly(self):
        cfg = project('[hotspots.files]\n"missing.py" = 10\n')
        rc, out = call(cfg, "hotspots")
        self.assertEqual(rc, 1, out)
        self.assertIn("missing.py: cannot read hotspot", out)

    def test_empty_budgets_pass_and_do_not_add_a_check_step(self):
        cfg = project("[check]\njobs = []\n")
        self.assertEqual(call(cfg, "hotspots")[0], 0)
        self.assertNotIn("== hotspots", run(cfg)[1])

    def test_invalid_budgets_fail_without_a_traceback(self):
        for budget in (-1, True, "many"):
            with self.subTest(budget=budget):
                cfg = project("")
                cfg.data["hotspots"]["files"] = {"src.py": budget}
                rc, out = call(cfg, "hotspots")
                self.assertEqual(rc, 1, out)
                self.assertIn("src.py: hotspot budget must be a nonnegative integer", out)


if __name__ == "__main__":
    unittest.main()
