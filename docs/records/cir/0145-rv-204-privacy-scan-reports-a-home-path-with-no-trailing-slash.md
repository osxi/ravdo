---
id: doc-cir-145
title: 'CIR-0145: RV-204: privacy scan reports a home path with no trailing slash'
type: other
created_date: '2026-11-27'
---

# CIR-0145: RV-204: privacy scan reports a home path with no trailing slash

**Title:** RV-204: privacy scan reports a bare Linux home directory

**Scope / outcome.** Linux home directory paths at the end of a line no longer require a trailing slash to be reported. Existing synthetic placeholder usernames remain allowed.

**Changes.** Two regex boundary changes in `privacy_scan.py`, regression tests in `tests/test_privacy_scan.py`, and an Unreleased entry in `framework/CHANGELOG.md`. No additional dependencies.

**Verification.** Six regression subtests captured RED, then all cases passed GREEN. Four related suites passed in full mode. Review restored permanent regression coverage. Fast check results recorded in Verification and Review fixes.

**Deviations.** Initial temporary tests were restored as permanent coverage after the coordinator clarified the code-only restriction.

**Discoveries and limits.** Exact placeholder boundaries prevent longer usernames sharing a placeholder prefix from being allowed. Scope covers bare Linux paths at end of line; macOS and Windows patterns are unchanged.

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish after one correction round (the coordinator's ambiguous 'privacy_scan.py only' note led the worker to drop its tests and CHANGELOG entry; restored). check --full green. Not verified: other delimiters after a bare home path, macOS and Windows paths. Reachable: .ravdo/ravdo scan and check in any project. Follow-ups: none.
