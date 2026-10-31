"""The parity checklist maps every row to done, a board task, or a stated drop."""

import re
import unittest

import support  # noqa: F401

CHECKLIST = support.REPO / "docs" / "process" / "parity-checklist.md"
TASKS = support.REPO / "backlog" / "tasks"
ROW = re.compile(r"^\|\s*([A-Z]+-\d+)\s*\|(.+)\|(.+)\|\s*$")
MAPPING = re.compile(r"^(done: \S.*|RV-\d+(, RV-\d+)*(: \S.*)?|dropped: \S.*)$")


def rows() -> list[tuple[str, str, str]]:
    out = []
    for line in CHECKLIST.read_text(encoding="utf-8").splitlines():
        match = ROW.match(line)
        if match:
            out.append((match[1], match[2].strip(), match[3].strip()))
    return out


class ParityChecklistTest(unittest.TestCase):
    def test_every_row_is_mapped(self):
        found = rows()
        self.assertGreater(len(found), 80, "the checklist should enumerate the source workflow")
        for key, item, mapping in found:
            self.assertTrue(item, f"{key}: empty source item")
            self.assertRegex(mapping, MAPPING, f"{key}: unmapped or malformed mapping")

    def test_row_ids_are_unique(self):
        keys = [key for key, _, _ in rows()]
        self.assertEqual(len(keys), len(set(keys)))

    def test_cited_tasks_exist_on_the_board(self):
        known = {p.name.split(" ")[0].upper() for p in TASKS.glob("rv-*.md")}
        for key, _, mapping in rows():
            for task in re.findall(r"\bRV-\d+\b", mapping):
                self.assertIn(task, known, f"{key}: {task} is not on the board")


if __name__ == "__main__":
    unittest.main()
