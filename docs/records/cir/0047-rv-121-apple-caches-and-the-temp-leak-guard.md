---
id: doc-cir-47
title: 'CIR-0047: RV-121 Apple caches and the temp leak guard'
type: other
created_date: '2026-11-08'
---

# CIR-0047: RV-121 Apple caches and the temp leak guard

Status: done 2026-11-08 · Tasks: RV-121 · Decisions: none · Commits: merge of feat/rv-121-apple-caches (board conflict resolved by hand)

**Scope / outcome.** The per-module leak guard in tests/run.py ignores Apple's `xcrun_db` lookup cache only when it is a regular, non-symlink file starting with the `XR1L` header; a test-owned `xcrun_db` or any other entry still fails the module.

**Changes** (significant only). tests/run.py; tests/test_run.py (three tests).

**Verification** RED then GREEN on test_run (9 tests). `TMPDIR=/tmp` fast (47.7s) and full (52.9s) suites green; check --full green (44s) after merge. Not verified: a real fresh `xcrun_db` write. The worker could not reproduce the original failure (the cache already existed), so the fix is proven only against synthetic files.

**Deviations.** Tolerates the cache instead of redirecting it: xcrun reads the same TMPDIR the tests use.

**Discoveries and limits.** If the cache appears under another name (e.g. a partial `xcrun_db-*`), extend `is_platform_cache`.

**Follow-ups** (task ids). None filed; reopen if a cold-cache macOS run still fails.

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass.

## Integration notes (coordinator)

The claim note on main and the worker's note on the branch both edited the task file; resolved by keeping both (see RV-125).
