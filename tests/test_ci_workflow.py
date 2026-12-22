"""This repo's CI (RV-339): hosted runners, every pull request checked, macOS, pinned actions.

The workflow is read as text: the framework uses the standard library only (ADR 0003).
"""

import re
import unittest

import support

WORKFLOWS = support.REPO / ".github" / "workflows"
CI = WORKFLOWS / "ci.yml"
DEPENDABOT = support.REPO / ".github" / "dependabot.yml"


def block(text: str, key: str, indent: int) -> str:
    """The lines nested under `key:` written at `indent` spaces; empty when there is no key."""
    found, inside = [], False
    for line in text.splitlines():
        if inside:
            if line.strip() and len(line) - len(line.lstrip()) <= indent:
                break
            found.append(line)
        elif line.startswith(" " * indent + f"{key}:"):
            inside = True
    return "\n".join(found)


class CiWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.text = CI.read_text(encoding="utf-8")

    def test_only_hosted_runners(self):
        for gone in ("CI_RUNNER", "self-hosted", "Self-hosted", "vars."):
            self.assertNotIn(gone, self.text)

    def test_every_pull_request_runs_and_record_only_pushes_are_skipped(self):
        triggers = block(self.text, "on", 0)
        self.assertIn("  pull_request:", triggers)
        self.assertNotIn("paths", block(triggers, "pull_request", 2))
        self.assertIn('paths-ignore: ["backlog/**", "docs/**"]', block(triggers, "push", 2))

    def test_the_matrix_covers_both_python_ends_and_macos(self):
        matrix = block(self.text, "matrix", 6)
        self.assertRegex(matrix, r"macos-")
        self.assertRegex(matrix, r"ubuntu-")
        for version in ('"3.11"', '"3.14"'):
            self.assertIn(version, matrix)
        self.assertNotIn("continue-on-error", self.text)

    def test_one_job_named_check_reports_the_whole_matrix(self):
        """Branch protection requires one context; matrix jobs report `name (values)` instead."""
        job = block(block(self.text, "jobs", 0), "check", 2)
        self.assertIn("needs: [test]", job)
        # A skipped required job counts as passed, so it must run when the matrix fails.
        self.assertIn("if: always()", job)
        self.assertIn("needs.test.result", job)
        self.assertIn('= "success"', job)
        self.assertNotRegex(job, r"(?m)^    name:")  # a job name would rename the context
        self.assertNotIn("matrix", job)

    def test_every_action_is_pinned_to_a_commit_with_its_tag_in_a_comment(self):
        for path in sorted(WORKFLOWS.glob("*.y*ml")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if re.match(r"\s*(- )?uses:", line):
                    with self.subTest(line=line.strip()):
                        self.assertRegex(line, r"uses: [\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$")

    def test_dependabot_updates_the_actions(self):
        self.assertTrue(DEPENDABOT.is_file(), ".github/dependabot.yml")
        text = DEPENDABOT.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^version: 2$")
        self.assertRegex(text, r"package-ecosystem: github-actions\n\s+directory: /\n")
        self.assertRegex(text, r"interval: weekly")


if __name__ == "__main__":
    unittest.main()
