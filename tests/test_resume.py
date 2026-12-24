"""`ravdo resume`: the one-screen state digest, on a throwaway git repo with a fake board."""

import contextlib
import io
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import config, resume


def sh(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def task(n: int, status: str = "In Progress", labels=(), body: str = "") -> dict:
    return {
        "id": f"RV-{n}",
        "title": f"t{n}",
        "status": status,
        "labels": list(labels),
        "body": body,
        "archived": False,
    }


NOTES = (
    "## Implementation Notes\n\n<!-- SECTION:NOTES:BEGIN -->\nfirst\n\nlatest note\n"
    "<!-- SECTION:NOTES:END -->\n"
)


class ResumeTest(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp()
        (self.root / "ravdo.toml").write_text('[project]\nprefix = "RV"\n', encoding="utf-8")
        sh(self.root, "init", "-q", "-b", "main")
        sh(self.root, "config", "user.email", "nobody")
        sh(self.root, "config", "user.name", "t")
        for i in range(7):
            (self.root / "f.txt").write_text(str(i), encoding="utf-8")
            sh(self.root, "add", ".")
            sh(self.root, "commit", "-q", "-m", f"commit {i}")
        self.cfg = config.load(self.root)
        self.tasks = {
            t["id"]: t
            for t in (task(1, body=NOTES), task(2, "To Do"), task(3, "Done", ["review-debt"]))
        }
        patcher = patch.object(
            resume.board, "snapshot", side_effect=lambda root: (self.tasks, set(), [])
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def reports(self, name: str, text: str) -> None:
        path = self.root / "reports" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_collects_every_section(self):
        self.reports("rv-1-handoff.md", "# x\nHANDOFF COMPLETE\n")
        self.reports("rv-2-handoff.md", "# y\nstill going\n")
        self.reports(
            "check/result.json", json.dumps({"passed": False, "failed": ["test"], "full": False})
        )
        data = resume.collect(self.cfg)
        self.assertEqual([t["id"] for t in data["in_progress"]], ["RV-1"])
        self.assertEqual(data["in_progress"][0]["note"], "latest note")
        self.assertEqual(
            {h["name"]: h["complete"] for h in data["handoffs"]},
            {"rv-1-handoff.md": True, "rv-2-handoff.md": False},
        )
        self.assertEqual([c["subject"] for c in data["commits"]][:2], ["commit 6", "commit 5"])
        self.assertEqual(len(data["commits"]), 5)
        self.assertEqual(data["worktrees"][0]["branch"], "main")
        self.assertEqual(data["check"]["failed"], ["test"])
        self.assertEqual(data["gates"]["debt"], ["RV-3"])
        self.assertFalse(data["gates"]["due"])

    def test_no_check_result_reads_as_none(self):
        self.assertIsNone(resume.collect(self.cfg)["check"])

    def test_text_stays_under_the_line_budget(self):
        self.tasks = {f"RV-{n}": task(n, body=NOTES) for n in range(1, 40)}
        for n in range(30):
            self.reports(f"rv-{n}-handoff.md", "x")
        text = resume.render(resume.collect(self.cfg))
        self.assertLessEqual(len(text.splitlines()), resume.MAX_LINES)
        self.assertIn("more", text)

    def test_json_keys_are_stable(self):
        data = resume.collect(self.cfg)
        self.assertEqual(data["version"], 1)
        self.assertEqual(
            sorted(data),
            [
                "check",
                "commits",
                "gates",
                "handoffs",
                "in_progress",
                "more",
                "owed",
                "version",
                "worktrees",
            ],
        )

    def test_main_prints_text_json_and_writes_the_file(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(resume.main(self.cfg, ["--write"]), 0)
        self.assertEqual(
            (self.root / "reports" / "resume.md").read_text(encoding="utf-8"), out.getvalue()
        )
        self.assertIn("RV-1", out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(resume.main(self.cfg, ["--json"]), 0)
        self.assertEqual(json.loads(out.getvalue())["version"], 1)

    def test_bad_argument_exits_2(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(resume.main(self.cfg, ["--nope"]), 2)

    def test_board_failure_is_reported_not_raised(self):
        with patch.object(
            resume.board, "snapshot", side_effect=resume.board_backend.BackendError("down")
        ):
            data = resume.collect(self.cfg)
        self.assertIn("down", data["gates"]["error"])
        self.assertIn("board unavailable", resume.render(data))


if __name__ == "__main__":
    unittest.main()
