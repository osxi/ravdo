---
id: doc-cir-205
title: 'CIR-0205: RV-250: changelog accept refuses while a release heading is hidden'
type: other
created_date: '2026-12-16'
---

# CIR-0205: RV-250: changelog accept refuses while a release heading is hidden

Worker: codex gpt-6.1-sol medium.

Status: done 2026-12-16 · Tasks: RV-250 · Decisions: none · Commits: 8962ad2

**Scope / outcome.** `changelog accept` refuses before it writes anything when a tagged release heading is hidden in a code fence or HTML comment, and names the hidden heading and where it is. Before, accepting the section above it accepted the enlarged section.

**Changes** (significant only). `changelog_accept.py` reuses the guard's `hidden_releases()` before reading a section. Six regression subcases in `test_changelog_check.py`; `checks.md`; CHANGELOG.

**Verification** RED: six subcases wrote a record instead of refusing. GREEN: `test_changelog_check` and `test_changelog_merge` under `test --full`. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: a downstream upgrade, non-Linux.

**Deviations.** None: reuses the guard's existing semantics (CIR-0162).

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable through `.ravdo/ravdo changelog accept <version>` (also `--file`).

## Integration notes (coordinator)

First Codex launch after RV-290. Merged with `worker finish`; `check --full` green; pushed.
