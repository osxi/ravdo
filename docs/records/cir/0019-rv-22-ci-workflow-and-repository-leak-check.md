---
id: doc-cir-19
title: 'CIR-0019: RV-22: CI workflow and repository leak check'
type: other
created_date: '2026-11-01'
---

# CIR-0019: RV-22: CI workflow and repository leak check

Status: done 2026-11-01 (criterion 3 moved to RV-102) · Tasks: RV-22, RV-102 · Decisions: none · Commits: see the Merge RV-22 commit

Provider and model: codex gpt-6.1-sol medium.

**Scope / outcome.** A GitHub Actions workflow runs the full check on Python 3.11 to 3.14 with full-history checkout. A repository leak gate scans tracked files, staged blobs, paths, commit messages and historical blobs across all refs against a git-ignored local patterns file; it withholds matches from diagnostics and fails closed on empty, malformed or tracked patterns files.

**Changes.** .github/workflows/ci.yml, framework/lib/ravdo/leak_check.py, a `leak` job in ravdo.toml `[check.extra]` (consumer projects unchanged), tests/test_leak_check.py (14 synthetic tests). The worker's CI and leak-gate text moved to CONTRIBUTING.md (Checks and CI).

**Verification.** `check --full` green after the merge (118s), leak job skipped for lack of patterns. Not verified: GitHub execution, Python 3.11 to 3.13 runtimes.

**Deviations.** Reused unittest discovery for e2e instead of a second runner. The gate also scans the index and all reachable history.

**Discoveries and limits.** The real audit needs the human's private patterns; the worker rightly did not invent any. Filed as RV-102.

**Follow-ups.** RV-102.

## Integration notes (coordinator)

Merge conflicted on README (took the RV-24 version and moved the worker's text to CONTRIBUTING) and on the task file (kept both notes). Full check passed.
