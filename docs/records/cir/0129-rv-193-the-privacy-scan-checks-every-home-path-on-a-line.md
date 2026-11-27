---
id: doc-cir-129
title: 'CIR-0129: RV-193: the privacy scan checks every home path on a line'
type: other
created_date: '2026-11-26'
---

# CIR-0129: RV-193: the privacy scan checks every home path on a line

**Title:** RV-193: privacy scan checks every home path on a line

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-193 · Decisions: None · Commit: 48f9889

**Scope / outcome.** An allowed placeholder home path no longer hides a later home path on the same
line.

**Changes.** privacy_scan.py home path check over all matches; tests; CHANGELOG.

**Verification.** RED captured (4 failing subtests); privacy scan suite and three related suites
GREEN in full mode. Fast check: `All checks passed. (240s)`. `check --full` left to the coordinator.

**Deviations.** None beyond the CHANGELOG line.

**Discoveries and limits.** The earlier check looked only at the first home path match, as the
email check did before RV-186. The pattern still needs a slash after a Linux or macOS user name.

**Follow-ups.** RV-204 (CORE-080: a home path with no trailing slash).

## Implementation notes (worker)
Reachable from a fresh start: `ravdo scan` and `check` run the scanner.

## Integration notes (coordinator)
Diff reviewed; CDR candidates: none. Coordinator `worker finish`: check --full green (304s).
