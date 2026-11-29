import unittest

import support  # noqa: F401
from ravdo import blocks, config, init


class BlocksTest(unittest.TestCase):
    def setUp(self):
        self.path = support.mkdtemp() / "AGENTS.md"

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

    def test_a_crlf_refresh_keeps_every_byte_outside_the_block(self):
        for name, markers in ((".gitignore", blocks.HASH), ("AGENTS.md", blocks.MD)):
            with self.subTest(name=name):
                path = self.path.with_name(name)
                begin, end = (marker.encode() for marker in markers)
                above = b"\xef\xbb\xbfabove\r\n\r\n"
                below = b"\r\nbelow\r\nno final newline"
                path.write_bytes(above + begin + b"\r\nold\r\n" + end + b"\r\n" + below)
                self.assertTrue(blocks.upsert(path, markers, "new\nsecond"))
                new = begin + b"\r\nnew\r\nsecond\r\n" + end + b"\r\n"
                self.assertEqual(path.read_bytes(), above + new + below)
                self.assertFalse(blocks.upsert(path, markers, "new\nsecond"))

    def test_mixed_line_endings_outside_the_block_stay(self):
        # The refreshed block keeps the ending of its own begin line, whatever surrounds it.
        for nl, above, below in (
            (b"\n", b"a\r\nb\n", b"c\r\nd\re\n"),
            (b"\r\n", b"a\nb\r\n", b"c\nd\r\n"),
        ):
            with self.subTest(nl=nl):
                begin, end = b"# ravdo:begin" + nl, b"# ravdo:end" + nl
                self.path.write_bytes(above + begin + b"old" + nl + end + below)
                self.assertTrue(blocks.upsert(self.path, blocks.HASH, "new"))
                self.assertEqual(self.path.read_bytes(), above + begin + b"new" + nl + end + below)
                self.assertFalse(blocks.upsert(self.path, blocks.HASH, "new"))

    def test_appends_to_a_crlf_file_in_crlf(self):
        block = b"# ravdo:begin\r\nbody\r\n# ravdo:end\r\n"
        for own, joined in (
            (b"mine\r\n", b"mine\r\n\r\n"),
            (b"a\r\nmine", b"a\r\nmine\r\n"),
            (b"mine\r\n\r\n", b"mine\r\n\r\n"),
        ):
            with self.subTest(own=own):
                self.path.write_bytes(own)
                self.assertTrue(blocks.upsert(self.path, blocks.HASH, "body"))
                self.assertEqual(self.path.read_bytes(), joined + block)
                self.assertFalse(blocks.upsert(self.path, blocks.HASH, "body"))

    def test_a_refresh_through_init_keeps_crlf_project_files(self):
        root = support.mkdtemp()
        files = {".gitignore": blocks.HASH, "AGENTS.md": blocks.MD}
        for name, (begin, end) in files.items():
            (root / name).write_bytes(f"mine\r\n{begin}\r\nold\r\n{end}\r\nbelow\r\n".encode())
        data = config.merge(config.DEFAULTS, {"project": {"name": "demo"}})
        cfg = config.Config(root, data)
        self.assertLessEqual(set(files), set(init.apply_blocks(root, cfg)))
        for name, (begin, end) in files.items():
            with self.subTest(name=name):
                out = (root / name).read_bytes()
                self.assertTrue(out.startswith(f"mine\r\n{begin}\r\n".encode()), out[:80])
                self.assertTrue(out.endswith(f"\r\n{end}\r\nbelow\r\n".encode()), out[-80:])
                self.assertNotIn(b"\n", out.replace(b"\r\n", b""))
        self.assertEqual(init.apply_blocks(root, cfg), [])

    def test_replacement_text_is_literal(self):
        self.path.write_text("<!-- ravdo:begin -->\nold\n<!-- ravdo:end -->\n")
        blocks.upsert(self.path, blocks.MD, r"keep \1 and \g<0>")
        self.assertIn(r"keep \1 and \g<0>", self.path.read_text())

    def test_removal_keeps_every_byte_outside_the_block(self):
        path = self.path.with_name("CLAUDE.md")
        managed = b"<!-- ravdo:begin -->\r\nold\r\n<!-- ravdo:end -->\r\n"
        for above, below in (
            (b"# CLAUDE.md\r\n\r\nMy rule.\r\n\r\n", b""),
            (b"", b"\r\nMy rule.\r\n\r\n"),
            (b"\r\nAbove.\r\n\r\n", b"\r\nBelow.\r\nno final newline"),
            (b"Above.\n\r\n", b"Below.\r\n"),
        ):
            with self.subTest(above=above, below=below):
                path.write_bytes(above + managed + below)
                self.assertTrue(blocks.remove(path, blocks.MD, "# CLAUDE.md"))
                self.assertEqual(path.read_bytes(), above + below)
                self.assertFalse(blocks.remove(path, blocks.MD, "# CLAUDE.md"))
                self.assertEqual(path.read_bytes(), above + below)

    def test_removal_leaves_a_non_utf8_file_without_a_block_alone(self):
        own = b"caf\xe9\r\nMy rule."
        self.path.write_bytes(own)
        self.assertFalse(blocks.remove(self.path, blocks.MD, "# CLAUDE.md"))
        self.assertEqual(self.path.read_bytes(), own)

    def test_removal_still_deletes_a_file_with_only_the_generated_header(self):
        for nl in ("\n", "\r\n"):
            with self.subTest(nl=nl):
                self.path.write_bytes(
                    ("# CLAUDE.md\n\n" + blocks.block(blocks.MD, "body")).replace("\n", nl).encode()
                )
                self.assertTrue(blocks.remove(self.path, blocks.MD, "# CLAUDE.md"))
                self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
