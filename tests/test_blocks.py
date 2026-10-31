import tempfile
import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import blocks


class BlocksTest(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "AGENTS.md"

    def test_render_replaces_known_placeholders_only(self):
        self.assertEqual(blocks.render("{{a}} {{b}}", a="1"), "1 {{b}}")

    def test_creates_with_header_then_is_idempotent(self):
        self.assertTrue(blocks.upsert(self.path, blocks.MD, "body", "# T\n\n"))
        self.assertEqual(
            self.path.read_text(), "# T\n\n<!-- ravdo:begin -->\nbody\n<!-- ravdo:end -->\n"
        )
        self.assertFalse(blocks.upsert(self.path, blocks.MD, "body", "# T\n\n"))

    def test_appends_to_an_existing_file_without_markers(self):
        self.path.write_text("mine\n")
        blocks.upsert(self.path, blocks.MD, "body")
        self.assertEqual(
            self.path.read_text(), "mine\n\n<!-- ravdo:begin -->\nbody\n<!-- ravdo:end -->\n"
        )

    def test_replaces_only_the_managed_region(self):
        self.path.write_text("above\n\n<!-- ravdo:begin -->\nold\n<!-- ravdo:end -->\n\nbelow\n")
        self.assertTrue(blocks.upsert(self.path, blocks.MD, "new"))
        self.assertEqual(
            self.path.read_text(),
            "above\n\n<!-- ravdo:begin -->\nnew\n<!-- ravdo:end -->\n\nbelow\n",
        )

    def test_replacement_text_is_literal(self):
        self.path.write_text("<!-- ravdo:begin -->\nold\n<!-- ravdo:end -->\n")
        blocks.upsert(self.path, blocks.MD, r"keep \1 and \g<0>")
        self.assertIn(r"keep \1 and \g<0>", self.path.read_text())


if __name__ == "__main__":
    unittest.main()
