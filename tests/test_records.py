import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import records  # noqa: E402


def tree() -> Path:
    d = Path(tempfile.mkdtemp())
    for k in (
        "docs/records/adr",
        "docs/records/cdr",
        "docs/records/cir",
        "backlog/decisions",
        "backlog/docs",
    ):
        (d / k).mkdir(parents=True)
    return d


class RecordsTest(unittest.TestCase):
    def test_ravdo_repo_is_clean(self):
        self.assertEqual(records.validate(support.REPO), [])

    def test_new_creates_numbered_file_link_and_index(self):
        d = tree()
        p = records.new("cdr", "Use thing: because", d, today="2026-01-02", prefix="AB")
        self.assertEqual(p.name, "0001-use-thing-because.md")
        self.assertEqual(records.validate(d), [])
        self.assertEqual(len(list((d / "backlog/decisions").glob("decision-cdr-1 - *.md"))), 1)
        self.assertIn("cdr/0001-use-thing-because.md", (d / records.INDEX).read_text())
        self.assertEqual(records.new("cdr", "Second", d).name, "0002-second.md")

    def test_templates_carry_the_project_prefix(self):
        d = tree()
        cir = records.new("cir", "Done thing", d, prefix="RV")
        adr = records.new("adr", "Pick thing", d, prefix="RV")
        self.assertIn("Tasks: RV-n", cir.read_text())
        self.assertIn("**Links.** RV-n", adr.read_text())

    def test_stale_index_detected(self):
        d = tree()
        records.new("adr", "x", d)
        (d / records.INDEX).write_text("hand edited\n")
        self.assertTrue(any("stale" in p for p in records.validate(d)))
        records.sync(d)
        self.assertEqual(records.validate(d), [])

    def test_missing_frontmatter_detected(self):
        d = tree()
        (d / "docs/records/adr/0001-x.md").write_text("# ADR-0001: x\n\nStatus: accepted\n")
        self.assertTrue(any("missing frontmatter" in p for p in records.validate(d)))

    def test_body_status_must_match_frontmatter(self):
        d = tree()
        p = records.new("adr", "y", d)
        p.write_text(p.read_text().replace("Status: proposed", "Status: accepted"))
        self.assertTrue(any("disagrees" in x for x in records.validate(d)))


if __name__ == "__main__":
    unittest.main()
