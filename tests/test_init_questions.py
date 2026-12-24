"""Stack detection and the install questions (RV-3): pure functions, no install needed."""

import io
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import support  # noqa: F401  (puts framework/lib on sys.path)
from ravdo import init_questions as iq


def project(*files: str) -> Path:
    root = support.mkdtemp(prefix="ravdo-detect-")
    for rel in files:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("")
    return root


class DetectStackTest(unittest.TestCase):
    def test_each_marker_picks_its_stack(self):
        cases = {
            "godot": ["project.godot"],
            "rails": ["Gemfile", "config/application.rb"],
            "python": ["pyproject.toml"],
            "node": ["package.json"],
            "rust": ["Cargo.toml"],
            "go": ["go.mod"],
        }
        for stack, files in cases.items():
            with self.subTest(stack):
                self.assertEqual(iq.detect_stack(project(*files)), (stack, [stack]))

    def test_empty_and_missing_directories_are_generic(self):
        self.assertEqual(iq.detect_stack(project()), ("generic", []))
        self.assertEqual(iq.detect_stack(Path("/nonexistent-ravdo-dir")), ("generic", []))

    def test_a_gemfile_alone_is_not_rails(self):
        self.assertEqual(iq.detect_stack(project("Gemfile")), ("generic", []))

    def test_ambiguous_markers_pick_the_first_in_marker_order_and_list_all(self):
        stack, found = iq.detect_stack(project("package.json", "pyproject.toml"))
        self.assertEqual((stack, found), ("python", ["python", "node"]))


class PrefixTest(unittest.TestCase):
    def test_initials_are_upper_case_and_capped_at_four(self):
        self.assertEqual(iq.default_prefix("Widget Shop"), "WS")
        self.assertEqual(iq.default_prefix("a b c d e f"), "ABCD")

    def test_short_names_fall_back_to_letters_then_ab(self):
        self.assertEqual(iq.default_prefix("ravdo"), "RA")
        self.assertEqual(iq.default_prefix("x"), "AB")
        self.assertEqual(iq.default_prefix("123"), "AB")

    def test_validation_is_letters_only_two_to_four(self):
        for good in ("ab", "RAV", "Abcd"):
            self.assertTrue(iq.valid_prefix(good), good)
        for bad in ("a", "abcde", "a1", "a-b", ""):
            self.assertFalse(iq.valid_prefix(bad), bad)


def args(**over):
    base = dict(
        name=None, prefix=None, stack=None, kind=None, agents=None, push=None,
        spelling=None, license=None, license_check=None, allowlist=None,
        board_backend=None, changelog=None, workflow=None, yes=False,
    )  # fmt: skip
    return SimpleNamespace(**{**base, **over})


class CollectTest(unittest.TestCase):
    def collect(self, target, tty=False, typed=(), **flags):
        with (
            mock.patch("sys.stdin.isatty", return_value=tty),
            mock.patch("builtins.input", side_effect=list(typed)) as ask,
            mock.patch("sys.stdout", new=io.StringIO()),
        ):
            return iq.collect(target, args(**flags), ["backlog-md", "flat"]), ask

    def test_defaults_without_a_tty_never_prompt(self):
        target = project("Cargo.toml")
        answers, ask = self.collect(target)
        ask.assert_not_called()
        self.assertEqual(answers.stack, "rust")
        self.assertEqual(answers.kind, "app")
        self.assertEqual(answers.agents, ["claude", "codex"])
        self.assertFalse(answers.push)
        self.assertEqual((answers.spelling, answers.license), ("off", "open"))
        self.assertEqual(
            (answers.license_check, answers.allowlist),
            (False, ["MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC"]),
        )
        self.assertEqual(answers.backend, "backlog-md")
        self.assertEqual(answers.prefix, iq.default_prefix(target.name))

    def test_godot_defaults_to_a_game(self):
        answers, _ = self.collect(project("project.godot"))
        self.assertEqual(answers.kind, "game")

    def test_yes_on_a_tty_never_prompts(self):
        _, ask = self.collect(project(), tty=True, yes=True)
        ask.assert_not_called()

    def test_flags_beat_defaults_and_skip_their_questions(self):
        answers, ask = self.collect(
            project("go.mod"), tty=True, typed=["", "", "", "", "", ""],
            name="Nine Lives", prefix="nl", stack="python", kind="cli", agents="claude",
            push="yes", spelling="en-US", license="closed", license_check="yes",
            allowlist="mit, ISC", board_backend="flat", workflow="../wf",
        )  # fmt: skip
        ask.assert_not_called()
        self.assertEqual(
            (answers.name, answers.prefix, answers.stack, answers.kind, answers.agents),
            ("Nine Lives", "NL", "python", "cli", ["claude"]),
        )
        self.assertEqual(
            (answers.push, answers.spelling, answers.license, answers.backend),
            (True, "en-US", "closed", "flat"),
        )
        self.assertEqual((answers.license_check, answers.allowlist), (True, ["MIT", "ISC"]))

    def test_enter_accepts_every_default_on_a_tty(self):
        target = project("package.json")
        answers, ask = self.collect(target, tty=True, typed=[""] * 12)
        self.assertEqual(ask.call_count, 12)
        self.assertEqual(answers.stack, "node")
        self.assertEqual(answers.workflow, "")

    def test_the_separate_workflow_repository_is_off_unless_named(self):
        self.assertEqual(self.collect(project())[0].workflow, "")
        self.assertEqual(self.collect(project(), workflow="../wf")[0].workflow, "../wf")
        answers, ask = self.collect(project(), tty=True, typed=[""] * 11 + ["../wf"])
        self.assertEqual(answers.workflow, "../wf")
        self.assertIn("empty: off", ask.call_args.args[0])

    def test_a_bad_answer_is_asked_again(self):
        answers, _ = self.collect(project(), tty=True, typed=["", "", "x1", "zz"] + [""] * 9)
        self.assertEqual(answers.prefix, "ZZ")

    def test_bad_flags_are_refused(self):
        for flag, value in (
            ("prefix", "a"), ("stack", "cobol"), ("kind", "toy"), ("agents", "claude,bot"),
            ("push", "maybe"), ("spelling", "fr"), ("license", "free"),
            ("license_check", "maybe"), ("allowlist", " , "),
        ):  # fmt: skip
            with self.subTest(flag), self.assertRaises(iq.BadAnswer):
                self.collect(project(), **{flag: value})

    def test_changelog_has_no_question_and_a_flag_is_kept_even_at_the_default(self):
        answers, _ = self.collect(project())
        self.assertIsNone(answers.changelog)
        answers, _ = self.collect(project(), changelog="CHANGELOG.md")
        self.assertEqual(answers.changelog, "CHANGELOG.md")

    def test_unknown_backend_is_refused_with_the_discovered_list(self):
        with self.assertRaises(iq.BadAnswer) as ctx:
            self.collect(project(), board_backend="nope")
        self.assertIn("backlog-md, flat", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
