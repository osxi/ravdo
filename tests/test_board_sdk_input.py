"""SDK boards answer malformed stdin with invalid-input (RV-78)."""

import json
import os
import subprocess
import sys
import unittest

import support

PYTHON = support.REPO / "framework" / "examples" / "board" / "python-board"


class MalformedStdinTest(unittest.TestCase):
    def create(self, stdin: str) -> tuple[int, dict]:
        root = support.mkdtemp().resolve()
        proc = subprocess.run(
            [sys.executable, str(PYTHON), "create"],
            input=stdin,
            capture_output=True,
            text=True,
            cwd=root,
            timeout=60,
            env={**os.environ, "RAVDO_ROOT": str(root)},
        )
        return proc.returncode, json.loads(proc.stdout or "{}")

    def test_non_json_stdin_exits_1_with_invalid_input(self):
        for bad in ("not json", "{"):
            rc, out = self.create(bad)
            self.assertEqual(rc, 1, bad)
            self.assertEqual(out.get("code"), "invalid-input", out)
            self.assertTrue(out.get("error"), out)

    def test_a_json_payload_that_is_not_an_object_is_invalid_input(self):
        rc, out = self.create("[1]")
        self.assertEqual((rc, out.get("code")), (1, "invalid-input"), out)


if __name__ == "__main__":
    unittest.main()
