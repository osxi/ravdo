---
id: doc-cir-40
title: 'CIR-0040: RV-118 Tests pass with a symlinked temp folder'
type: other
created_date: '2026-11-08'
---

# CIR-0040: RV-118 Tests pass with a symlinked temp folder

Status: done 2026-11-08 · Tasks: RV-118 · Decisions: None · Commits: merge of feat/rv-118-tmp-symlink

**Scope / outcome.** The fast and full suites pass on macOS with the default TMPDIR (`/var` -> `/private/var`), so `check` is green on a fresh Mac.

**Changes** (significant only). tests/support.py and five TemporaryDirectory suites resolve temp roots once; five plugin fixtures compare resolved roots; test_run.py runs the plugin-backed dispatch suite under a symlinked temp root on any OS.

**Verification** RED on the eight failing modules and the new regression, then GREEN; check --full green (44s) after merge with no TMPDIR override. Not verified: Linux and Windows. Worker: codex gpt-6.1-sol medium; accepted first pass.

**Deviations.** No product change: root discovery already resolves paths; only tests and fixtures compared unresolved paths.

**Discoveries and limits.** With TMPDIR=/tmp, Apple's `xcrun_db` cache files trip the temp-leak guard.

**Follow-ups** (task ids). RV-121 (Apple tool caches and the leak guard).

## Implementation notes (worker)

## Integration notes (coordinator)

CDR candidates: none.
