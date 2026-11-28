"""The README's commands name real ravdo commands, and the quickstart keeps its promises."""

import re
import tomllib
import unittest

import support  # noqa: F401
from ravdo import dispatch, presets  # noqa: E402

README = (support.REPO / "README.md").read_text(encoding="utf-8")
ENTRY = re.compile(r"(?:^|\s)(?:\.ravdo/ravdo|ravdo/framework/ravdo|framework/ravdo)\s+(\S+)")


def sh_commands() -> list[str]:
    blocks = re.findall(r"```sh\n(.*?)```", README, re.S)
    return [line.strip() for block in blocks for line in block.splitlines() if line.strip()]


def inline_commands() -> list[str]:
    spans = re.findall(r"`([^`\n]+)`", README)
    return [s for s in spans if ENTRY.search(s)]


class ReadmeCommandsTest(unittest.TestCase):
    def test_every_command_is_a_real_builtin(self):
        found = [m.group(1) for c in sh_commands() + inline_commands() if (m := ENTRY.search(c))]
        self.assertGreaterEqual(len(found), 8)
        for name in found:
            self.assertIn(name, dispatch.BUILTINS, f"README uses unknown command {name!r}")

    def test_quickstart_order_and_entry_points(self):
        cmds = sh_commands()
        joined = "\n".join(cmds)
        self.assertLess(joined.index("ravdo init"), joined.index("ravdo doctor"))
        self.assertLess(joined.index("ravdo doctor"), joined.index("ravdo ready"))
        self.assertLess(README.index("## Install"), README.index("## Kickoff"))
        self.assertIn("run the kickoff", README)
        self.assertIn("not on your `PATH`", README)
        self.assertIn(".ravdo/ravdo", README)
        self.assertIn("framework/ravdo", README)

    def test_readme_names_every_bundled_preset(self):
        match = re.search(r"The detected stack picks a preset.*?fills in", README, re.S)
        self.assertIsNotNone(match, "README no longer describes how the stack picks a preset")
        sentence = match.group(0).lower()
        self.assertTrue(presets.names(), "no bundled presets found")
        for name in presets.names():
            self.assertIn(name, sentence, f"README preset sentence omits bundled preset {name!r}")

    def test_contributing_explains_self_hosting(self):
        body = (support.REPO / "CONTRIBUTING.md").read_text(encoding="utf-8")
        for phrase in ("self mode", "check --jobs 4", "worker launch", "wave.md", "records sync"):
            self.assertIn(phrase, body)
        for line in (m.group(1) for m in ENTRY.finditer(body)):
            self.assertIn(line, dispatch.BUILTINS)

    def test_contributing_names_the_configured_test_command(self):
        body = (support.REPO / "CONTRIBUTING.md").read_text(encoding="utf-8")
        section = body.split("## Checks and CI", 1)
        self.assertEqual(len(section), 2, "CONTRIBUTING no longer has a Checks and CI section")
        checks = re.split(r"\n## ", section[1], maxsplit=1)[0]
        commands = tomllib.loads((support.REPO / "ravdo.toml").read_text(encoding="utf-8"))
        test = commands["commands"]["test"]
        self.assertIn(f"`{test}`", checks, "Checks and CI does not name [commands] test")


if __name__ == "__main__":
    unittest.main()
