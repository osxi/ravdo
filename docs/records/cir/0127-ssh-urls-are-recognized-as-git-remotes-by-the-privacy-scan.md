---
id: doc-cir-127
title: 'CIR-0127: RV-192: SSH URLs are recognized as git remotes by the privacy scan'
type: other
created_date: '2026-11-26'
---

# CIR-0127: RV-192: SSH URLs are recognized as git remotes by the privacy scan

Status: done 2026-11-26 · Tasks: RV-192 · Decisions: None · Commit: 3b2ab48

**Scope / outcome.** An SSH URL with the git user and an owner/repository path no longer produces a false email finding. A separate reportable address on that line still produces a finding.

**Changes.** privacy_scan.py `allowed_email()`; tests; CHANGELOG. Added a scheme-aware slash-path allowance to the existing per-address filter and regression cases in the privacy scan suite.

**Verification.** RED captured before implementation; full privacy scan suite GREEN afterward. Full repository check: `All checks passed. (148s)`; 67 full test modules passed. Final fast check: `All checks passed. (211s)`; 67 fast modules passed. External SSH connections were not tested because this is text classification. Fresh-start scan/check commands reach the change directly. Coordinator `check --full`: All checks passed (344s). Worker: codex gpt-6.1-sol medium.

**Deviations.** None beyond the implementation choices described above.

**Discoveries and limits.** The existing colon-path allowance covered SCP-style remotes but did not recognize SSH URL slash paths. No URL parsing dependency or connection to a remote is needed.

**Follow-ups.** None.

## Implementation notes (worker)
Normal `.ravdo/ravdo scan` and check commands reach this behavior from a fresh start. No configuration or migration is required.

## Integration notes (coordinator)
Reviewed the diff: the allowance needs the literal `ssh://` scheme, the `git@` user and an owner/repo path. CDR candidates: none. Merged with `worker finish`; check --full green.
