---
id: RV-121
title: '[EN-006] Keep Apple tool caches from tripping the temp leak guard'
status: Done
assignee:
  - '@rv121'
created_date: '2026-11-08 18:14'
updated_date: '2026-11-09 01:52'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-1
dependencies: []
priority: low
type: bug
ordinal: 118000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
During RV-118 verification on macOS, TMPDIR=/tmp .ravdo/ravdo test --jobs 4 passed module assertions but failed the runner leak guard because Apple tools left xcrun_db in private module temp directories. The full run had the same result. Investigate the cache source and isolate platform caches while preserving detection of test-owned leaks. This is separate from resolving symlink aliases in test roots; the fast suite passes with the default macOS TMPDIR.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 On macOS, fast and full suites with TMPDIR=/tmp pass without xcrun_db leak failures, while the seeded test leak is still detected.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Wave 1 (2026-11-08): claude sonnet high, launched from HERDR_WS=w5.

Runner leak guard ignores Apple's xcrun_db only when it is a regular file starting with xcrun's XR1L header; other entries still leak. Could not reproduce a fresh xcrun_db write locally; fix is cache-aware, not cause-eliminating.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Leak guard ignores Apple's xcrun_db cache (XR1L header, regular file) while still catching test leaks; original failure not reproduced, synthetic proof only. CIR-0047.
<!-- SECTION:FINAL_SUMMARY:END -->
