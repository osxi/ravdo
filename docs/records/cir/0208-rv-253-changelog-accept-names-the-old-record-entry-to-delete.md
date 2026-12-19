---
id: doc-cir-208
title: 'CIR-0208: RV-253: changelog accept names the old record entry to delete'
type: other
created_date: '2026-12-19'
---

# CIR-0208: RV-253: changelog accept names the old record entry to delete

Worker: claude sonnet medium.

Status: done 2026-12-19 · Tasks: RV-253 · Decisions: none · Commits: 4a78985, 7edb18a

**Scope / outcome.** `changelog accept` on a section with no new line and an old record entry names the entry to delete, in the wording `check` uses, and writes nothing.

**Changes** (significant only). `changelog_accept.accept()`; tests in `test_changelog_check.py`; `checks.md`; CHANGELOG.

**Verification** RED: 2 subtest failures (the old message said only "nothing to accept"). GREEN: `test --full test_changelog_check`. Worker `check --jobs 4`: `All checks passed.` after one run that failed in the unrelated `test_install` flake (RV-304). Coordinator `check --full` green at merge. Not verified: a downstream upgrade, non-Linux.

**Deviations.** Advises a hand edit and never removes the entry, as `check` does (CIR-0163). A record that cannot be used, or a section no tag holds, keeps its earlier message.

**Discoveries and limits.** The `--file` form has no dedicated test (it uses the same record key).

**Follow-ups** (task ids). None (the flake is RV-304).

## Implementation notes (worker)

Reachable through `.ravdo/ravdo changelog accept <version>`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
