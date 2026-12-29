"""The privacy scan's whole-text conditions hide no finding of the line by line rules (RV-434).

Matching texts are put together from fragments, so that the scan does not report this file.
"""

import contextlib
import io
import random
import re
import string
import unittest
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from unittest import mock

import support
from ravdo import privacy_scan  # noqa: E402

LINE_BREAKS = "\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029"
NEIGHBORS = string.punctuation + " \t\x1f" + LINE_BREAKS + "aZ0\u00e9\u0663\u00a0\ufeff"
ARABIC_THREE = "\u0663"
LONG_S, KELVIN = "\u017f", "\u212a"
WORD, NEVER = r"\w", r"(?!)"


@dataclass(frozen=True)
class Planted:
    """A shortest match of a rule, and the neighbors with which the rule does not match."""

    rule: str
    text: str
    hidden_after: str = NEVER
    hidden_before: str = NEVER


def planted_secrets() -> list[Planted]:
    names = ["api_key", "api-key", "apikey", "secret", "password", "passwd", "token", "ToKeN"]
    names += [f"{LONG_S}ecret", f"to{KELVIN}en"]
    texts = [f'{name}="{"x" * 12}"' for name in names]
    texts += [f"token \t: '{'x' * 12}'", f'token\u00a0=\u00a0"{" " * 12}"']
    return [Planted("generic secret assignment", text) for text in texts]


PLANTED = [
    Planted("private key", "-----BEGIN " + "PRIVATE KEY-----"),
    Planted("private key", "-----BEGIN RSA " + "PRIVATE KEY-----"),
    Planted("AWS key", "AKIA" + "0" * 16),
    Planted("AWS key", "AKIA" + "Z" * 16),
    *(Planted("GitHub token", f"gh{kind}_" + "a" * 30) for kind in "pousr"),
    Planted("API key (sk-)", "sk-" + "a" * 24, hidden_before=r"[A-Za-z0-9_-]"),
    Planted("API key (sk-)", "sk-" + "_-" * 12, hidden_before=r"[A-Za-z0-9_-]"),
    *planted_secrets(),
    Planted("email address", "a" + "@b.co"),
    Planted("email address", "%" + "@-.co"),
    Planted("US phone", "555-123" + "-4567", hidden_after=WORD, hidden_before=WORD),
    Planted("US phone", "555.123" + " 4567", hidden_after=WORD, hidden_before=WORD),
    Planted("US phone", "(555) 123" + ".4567", hidden_after=WORD),
    Planted(
        "US phone",
        "-".join(ARABIC_THREE * size for size in (3, 3, 4)),
        hidden_after=WORD,
        hidden_before=WORD,
    ),
    Planted("SSN", "123-45" + "-6789", hidden_after=WORD, hidden_before=WORD),
    Planted(
        "SSN",
        "-".join(ARABIC_THREE * size for size in (3, 2, 4)),
        hidden_after=WORD,
        hidden_before=WORD,
    ),
    Planted("home path", "/home" + "/z/"),
    Planted("home path", "/home" + "/z", hidden_after=rf"[^a-z0-9_/{LINE_BREAKS}-]"),
    Planted("home path", "/Users" + "/Z/"),
    Planted("home path", "C:" + "\\Users\\"),
]

LETTERS = "a" * 12, "a" * 11, "a" * 5 + "\n" + "a" * 7
SPACES = "", " ", "\t", "\u00a0", "\n"
QUOTES = '"', "'", ""
DIGIT_BREAKS = "-", ".", " ", "\u00a0", "\n", ""
OUTSIDE = "", " ", "(", "x", "0", "_", "-", "\u00e9"
NEARLY = {
    "private key": (
        ("-----BEGIN ", "----BEGIN ", "-----BEGIN", "-----BEGIN\n"),
        ("", "RSA ", "rsa ", "EC\u2028"),
        ("PRIVATE KEY", "PRIVATE KEY", "PRIVATE  KEY", "Private Key"),
        ("-----", "-----", "----", "\n-----"),
    ),
    "AWS key": (
        ("AKIA", "AKIA", "AKI", "akia", "AKIA\n"),
        ("0" * 16, "Z9" * 8, "0" * 15, "z" * 16, "0" * 8 + "\r" + "0" * 8),
    ),
    "GitHub token": (
        ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "ghx_", "gh_", "GHP_"),
        ("a" * 30, "Z9" * 15, "a" * 29, "a" * 15 + "_" + "a" * 15, "a" * 15 + "\n" + "a" * 15),
    ),
    "API key (sk-)": (
        OUTSIDE,
        ("sk-", "sk-", "sk_", "SK-", "sk"),
        ("a" * 24, "-_" * 12, "a" * 23, "a" * 23 + "\u00e9", "a" * 12 + "\f" + "a" * 12),
    ),
    "generic secret assignment": (
        ("api_key", "api-key", "APIKEY", "api key", "secret", f"{LONG_S}ecret", "passwd")
        + ("password", "passwrd", "token", f"to{KELVIN}en", "tok"),
        SPACES,
        (":", "=", "=", "->"),
        SPACES,
        QUOTES,
        LETTERS,
        QUOTES,
    ),
    "email address": (
        ("a", "%", "+", "\u00e9", " ", "git", ""),
        ("@", "@", "@", "@\n", " at "),
        ("b", "-", "github", "example", "\u00e9", ""),
        (".", ".", ",", "\x85."),
        ("co", "com", "c", "c\u00e9", "com:o/r"),
    ),
    "US phone": (
        OUTSIDE,
        ("555", ARABIC_THREE * 3, "55"),
        ("", ")", "))"),
        DIGIT_BREAKS,
        ("123", "123", "12", "1234"),
        DIGIT_BREAKS,
        ("4567", ARABIC_THREE * 4, "456", "45678"),
        OUTSIDE,
    ),
    "SSN": (
        OUTSIDE,
        ("123", ARABIC_THREE * 3, "12"),
        ("-", "-", "-", ".", "\n"),
        ("45", "45", "4", "456"),
        ("-", "-", "-", " ", "\n"),
        ("6789", ARABIC_THREE * 4, "678", "67890"),
        OUTSIDE,
    ),
    "home path": (
        ("/home/", "/home/", "/Users/", "/user/", "/Home/")
        + ("C:" + "\\Users\\", "C:" + "\\Users", "C:/Users/"),
        ("z", "zed", "Zed", "user", "example", "0", ""),
        ("/", "", " ", "\n", "\u2029/", ":/home" + "/z"),
    ),
}
JOINS = *LINE_BREAKS, " ", "", "  # privacy" + "-ok\n"


def nearly_matching_text(rng: random.Random) -> str:
    """One to three near matches: each part is the first, right one or any of its variants."""
    pieces = []
    for _ in range(rng.randint(1, 3)):
        parts = NEARLY[rng.choice(list(NEARLY))]
        pieces.append(rng.choice(JOINS))
        pieces += [part[0] if rng.random() < 0.6 else rng.choice(part) for part in parts]
    return "".join([*pieces, rng.choice(JOINS)])


class ScannedTexts(unittest.TestCase):
    def folder_of(self, texts: list[str]) -> tuple[Path, list[str]]:
        folder = support.mkdtemp()
        rels = [f"{number}.txt" for number in range(len(texts))]
        for rel, text in zip(rels, texts, strict=True):
            (folder / rel).write_bytes(text.encode())
        return folder, rels

    def findings(self, folder: Path, rels: list[str]) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            hits = privacy_scan.scan(folder, rels, ())
        lines = out.getvalue().splitlines()
        self.assertEqual(hits, len(lines))
        return lines


class TestPlantedPositives(ScannedTexts):
    """Each match is reported with its path, its line and the rule's message."""

    def assert_found(self, cases: list[tuple[Planted, str, int]]) -> None:
        folder, rels = self.folder_of([text for _, text, _ in cases])
        found = set(self.findings(folder, rels))
        for rel, (planted, text, line) in zip(rels, cases, strict=True):
            hint = privacy_scan.EMAIL_HINT if planted.rule == "email address" else ""
            expected = f"{rel}:{line}: possible {planted.rule}{hint}"
            if expected not in found:
                with self.subTest(rule=planted.rule, text=ascii(text)):
                    self.fail(f"not reported: {expected}")

    def test_every_rule_has_a_planted_positive(self):
        self.assertEqual({planted.rule for planted in PLANTED}, set(privacy_scan.PATTERNS))

    def test_a_match_is_found_on_the_first_and_the_last_line_with_every_line_end(self):
        cases = []
        for planted in PLANTED:
            for end in ("\n", "\r\n"):
                cases += [
                    (planted, f"{planted.text}{end}two{end}", 1),
                    (planted, f"one{end}{planted.text}{end}three{end}", 2),
                    (planted, f"one{end}two{end}{planted.text}{end}", 3),
                    (planted, f"one{end}two{end}{planted.text}", 3),
                ]
            cases.append((planted, planted.text, 1))
        self.assert_found(cases)

    def test_a_match_is_found_next_to_every_boundary_character(self):
        cases = []
        for planted in PLANTED:
            for neighbor in NEIGHBORS:
                if not re.match(planted.hidden_before, neighbor):
                    line = 3 if neighbor in LINE_BREAKS else 2
                    cases.append((planted, f"one\n{neighbor}{planted.text}\nlast", line))
                if not re.match(planted.hidden_after, neighbor):
                    cases.append((planted, f"one\n{planted.text}{neighbor}\nlast", 2))
        self.assert_found(cases)


class TestConditions(ScannedTexts):
    def test_every_condition_belongs_to_a_rule(self):
        self.assertLessEqual(set(privacy_scan.CONDITIONS), set(privacy_scan.PATTERNS))

    def test_a_text_without_any_condition_is_not_read_by_line(self):
        self.assertEqual(privacy_scan.rules_to_read("plain\ntext\n"), {})

    def test_only_the_rules_whose_condition_holds_are_read_by_line(self):
        rules = privacy_scan.rules_to_read("one\nAKIA\n")
        self.assertEqual(rules, {"AWS key": privacy_scan.PATTERNS["AWS key"]})

    def test_a_new_rule_without_a_condition_is_scanned_in_full(self):
        folder, rels = self.folder_of(["one\ntwo zebra\nthree\nzebra"])
        with mock.patch.dict(privacy_scan.PATTERNS, {"zebra": re.compile("zebra$")}):
            found = self.findings(folder, rels)
        self.assertEqual(found, ["0.txt:2: possible zebra", "0.txt:4: possible zebra"])

    def test_generated_near_matches_give_the_same_findings_without_the_conditions(self):
        rng = random.Random(434)
        texts = [nearly_matching_text(rng) for _ in range(10_000)]
        folder, rels = self.folder_of(texts)
        found = self.findings(folder, rels)
        with mock.patch.dict(privacy_scan.CONDITIONS, clear=True):
            self.assertEqual(found, self.findings(folder, rels))
        read = Counter(rule for text in texts for rule in privacy_scan.rules_to_read(text))
        for rule in privacy_scan.PATTERNS:
            with self.subTest(rule=rule):
                self.assertGreater(sum(f"possible {rule}" in line for line in found), 100)
                self.assertGreater(len(texts) - read[rule], 100)


if __name__ == "__main__":
    unittest.main()
