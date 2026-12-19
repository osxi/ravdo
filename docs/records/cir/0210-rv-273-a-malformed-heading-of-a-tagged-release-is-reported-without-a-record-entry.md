---
id: doc-cir-210
title: 'CIR-0210: RV-273: a malformed heading of a tagged release is reported without a record entry'
type: other
created_date: '2026-12-19'
---

# CIR-0210: RV-273: a malformed heading of a tagged release is reported without a record entry

Worker: codex gpt-6.1-sol medium.

Status: done 2026-12-19 · Tasks: RV-273 · Decisions: none · Commits: d9bde23

**Scope / outcome.** With a tagged `## 0.2.0` changed to `##0.2.0` and no record entry, the changelog guard fails and names the line. Before, it printed `headings are ok`.

**Changes** (significant only). `changelog_check.py` recognizes a tagged version heading missing the space after `##`, reusing the version parser and tag-heading lookup. Tests in `test_changelog_check.py`; `checks.md`; CHANGELOG.

**Verification** RED: both tag spellings returned 0. GREEN: `test_changelog_check` and `test_changelog_merge` under `test --full`. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: a downstream upgrade, non-Linux.

**Deviations.** Only the missing space after `##` is recognized; other malformed shapes are outside this slice.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: the `changelog` check job runs in every `check`.

## Integration notes (coordinator)

Launch stopped at a Codex update prompt (named correctly by RV-290); the coordinator skipped it and used `worker resume`. Merged with `worker finish`; `check --full` green; pushed.
