"""The README's commands name real ravdo commands, and the quickstart keeps its promises."""

import re
import tomllib
import unittest

import support  # noqa: F401
from ravdo import dispatch, init, presets  # noqa: E402

README = (support.REPO / "README.md").read_text(encoding="utf-8")
GUIDE_PATH = support.REPO / "docs/guide.md"
GUIDE = GUIDE_PATH.read_text(encoding="utf-8") if GUIDE_PATH.is_file() else ""
README_WORDS = 1200  # the entry-doc budget; docs-budget itself measures only the agent entry files
SECTIONS = [
    "Why",
    "What you get",
    "Quickstart",
    "Your first wave",
    "Learn more",
    "Status and license",
]
ENTRY = re.compile(r"(?:^|\s)(?:\.ravdo/ravdo|ravdo/framework/ravdo|framework/ravdo)\s+(\S+)")


def flat(name: str) -> str:
    """A repo doc with its line wrapping removed, so phrases match across lines."""
    return " ".join((support.REPO / name).read_text(encoding="utf-8").split())


def sh_commands(text: str) -> list[str]:
    blocks = re.findall(r"```sh\n(.*?)```", text, re.S)
    return [line.strip() for block in blocks for line in block.splitlines() if line.strip()]


def inline_commands(text: str) -> list[str]:
    spans = re.findall(r"`([^`\n]+)`", text)
    return [s for s in spans if ENTRY.search(s)]


def prose(text: str) -> str:
    return re.sub(r"^```.*?^```$", "", text, flags=re.S | re.M)


def anchors(text: str) -> set[str]:
    """GitHub's heading slugs (no repeated headings in these files)."""
    heads = re.findall(r"^#+ (.+)$", prose(text), re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in heads}


def broken_links(path) -> list[str]:
    text = prose(path.read_text(encoding="utf-8"))
    broken = []
    for link in re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text):
        if re.match(r"[a-z]+:", link):
            continue
        rel, _, anchor = link.partition("#")
        target = path.parent / rel if rel else path
        if not target.exists():
            broken.append(link)
        elif anchor and anchor not in anchors(target.read_text(encoding="utf-8")):
            broken.append(link)
    return broken


class ReadmeCommandsTest(unittest.TestCase):
    def test_every_command_is_a_real_builtin(self):
        for label, text, least in (("README", README, 3), ("docs/guide.md", GUIDE, 12)):
            with self.subTest(label):
                found = [
                    m.group(1)
                    for c in sh_commands(text) + inline_commands(text)
                    if (m := ENTRY.search(c))
                ]
                self.assertGreaterEqual(len(found), least)
                for name in found:
                    self.assertIn(name, dispatch.BUILTINS, f"{label} uses unknown command {name!r}")

    def test_quickstart_order_and_entry_points(self):
        joined = "\n".join(sh_commands(README))
        self.assertLess(joined.index("ravdo init"), joined.index("ravdo doctor"))
        quickstart = README.split("## Quickstart", 1)[1].split("\n## ", 1)[0]
        self.assertIn("run the kickoff", quickstart)
        self.assertIn("not on your `PATH`", quickstart)
        self.assertIn("ravdo/framework/ravdo init", quickstart)

    def test_new_projects_start_from_the_release_of_this_version(self):
        """init pins only a release, and the main branch can be ahead of one (RV-400)."""
        url = "https://github.com/osxi/ravdo.git"
        clone = f"git clone --depth 1 --branch v{init.version()} {url} ravdo"
        for label, text in (("README", README), ("docs/guide.md", GUIDE)):
            with self.subTest(label):
                self.assertIn(clone, sh_commands(text))

    def test_the_note_about_v0_6_0_goes_with_v0_7_0(self):
        """Until then the clone command gets a release whose init does not pin (RV-400)."""
        before = tuple(int(n) for n in init.version().split(".")[:2]) < (0, 7)
        for name in ("README.md", "docs/guide.md"):
            with self.subTest(name):
                noted = "does not know `--framework`" in flat(name)
                self.assertEqual(noted, before, "the v0.6.0 note is for versions before 0.7.0")

    def test_guide_kickoff_order(self):
        joined = "\n".join(sh_commands(GUIDE))
        self.assertLess(joined.index("ravdo init"), joined.index("ravdo doctor"))
        self.assertLess(joined.index("ravdo doctor"), joined.index("ravdo ready"))

    def test_guide_says_how_to_replace_existing_tooling(self):
        parts = GUIDE.split("\n## Replace existing tooling\n", 1)
        self.assertEqual(len(parts), 2, "the guide has no section on replacing existing tooling")
        section = " ".join(parts[1].split("\n## ", 1)[0].split())
        steps = ["Baseline", "Map", "Rehearse", "Install", "Sync records", "Compare", "Delete"]
        places = [section.find(f"**{step}.**") for step in steps]
        self.assertNotIn(-1, places, f"a step of {steps} is missing")
        self.assertEqual(places, sorted(places), "the steps are out of order")
        for phrase in (
            "records sync",
            "its own commit",
            "kickoff",
            "ready --warnings",
            "[docs_budget]",
        ):
            self.assertIn(phrase, section)

    def test_guide_names_every_bundled_preset(self):
        match = re.search(r"The detected stack picks a preset.*?fills in", GUIDE, re.S)
        self.assertIsNotNone(match, "the guide no longer describes how the stack picks a preset")
        sentence = match.group(0).lower()
        self.assertTrue(presets.names(), "no bundled presets found")
        for name in presets.names():
            self.assertIn(name, sentence, f"guide preset sentence omits bundled preset {name!r}")

    def test_readme_sections_in_order(self):
        self.assertEqual(re.findall(r"^## (.+)$", prose(README), re.M), SECTIONS)

    def test_readme_opens_with_badges_and_shows_the_flow(self):
        opening = README.split("\n## ", 1)[0]
        for badge in ("actions/workflows/ci.yml/badge.svg", "/badge/license-MIT-", "/v/tag/"):
            self.assertIn(badge, opening)
        # The license badge is fixed text, so it must follow the file.
        self.assertTrue((support.REPO / "LICENSE").read_text().startswith("MIT License\n"))
        self.assertTrue((support.REPO / ".github/workflows/ci.yml").is_file())
        self.assertIn("```mermaid\n", README)

    def test_readme_stays_short(self):
        self.assertLessEqual(len(README.split()), README_WORDS)

    def test_links_and_anchors_resolve(self):
        for path in (support.REPO / "README.md", GUIDE_PATH):
            with self.subTest(path.name):
                self.assertEqual(broken_links(path), [])

    def test_the_demo_image_holds_nothing_private(self):
        # The privacy scan skips .svg files, so this looks inside the one the README shows.
        body = (support.REPO / "docs/assets/demo.svg").read_text(encoding="utf-8")
        for private in ("/home/", "/Users/", "/tmp/", "@"):
            self.assertNotIn(private, body)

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

    def test_contributing_covers_the_fork_flow_without_herdr_or_asdf(self):
        body = flat("CONTRIBUTING.md")
        for phrase in ("Fork", "pull request", "You do not need Herdr or asdf"):
            self.assertIn(phrase, body)

    def test_credits_name_backlog_md_gdunit4_and_gdtoolkit(self):
        body = flat("CREDITS.md")
        for url in (
            "https://github.com/MrLesk/Backlog.md",
            "https://github.com/MikeSchulze/gdUnit4",
            "https://github.com/Scony/godot-gdscript-toolkit",
        ):
            self.assertIn(url, body)

    def test_vision_owns_up_to_the_network_calls(self):
        non_goals = flat("docs/product/vision.md").split("## Non-goals", 1)[1]
        for phrase in ("`doctor`", "newer release", "`--offline`", "`npx`"):
            self.assertIn(phrase, non_goals)

    def test_readme_requirements_name_the_macos_limit_and_what_the_opt_out_gives_up(self):
        needs = flat("README.md").split("## Quickstart", 1)[1].split("```sh", 1)[0]
        for phrase in (
            "On macOS",
            "temp files",
            "refuses",
            'sandbox = "off"',
            "with your permissions",
        ):
            self.assertIn(phrase, needs)

    def test_readme_says_a_wave_does_not_need_herdr(self):
        wave = flat("README.md").split("## Your first wave", 1)[1].split("## Learn more", 1)[0]
        self.assertNotIn("required for now", wave)
        self.assertIn("your agent and git are all you need", wave)
        needs = flat("docs/guide.md").split("## What you need", 1)[1].split("## Install", 1)[0]
        self.assertIn("(optional)", needs)


if __name__ == "__main__":
    unittest.main()
