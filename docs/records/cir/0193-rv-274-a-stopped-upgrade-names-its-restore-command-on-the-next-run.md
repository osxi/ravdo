---
id: doc-cir-193
title: 'CIR-0193: RV-274: a stopped upgrade names its restore command on the next run'
type: other
created_date: '2026-12-05'
---

# CIR-0193: RV-274: a stopped upgrade names its restore command on the next run

Worker: claude sonnet medium.

Status: done 2026-12-05 · Tasks: RV-274 · Decisions: CDR-0013 (context) · Commits: 9392efe

**Scope / outcome.** After an upgrade stopped with no visible output (closed terminal, SIGKILL), the next `upgrade` or `doctor` prints the restore command; before, upgrade only asked to commit or stash.

**Changes** (significant only). `upgrade.py`: a start marker in the git directory (`ravdo-upgrade-started`) written before the tree changes and removed on commit; `unfinished_upgrade`, `stopped_note` on the lock-read and dirty-tree refusals; the restore command removes the marker last. `doctor_checks.py` reports it with a `fix:` line. `UnfinishedUpgradeTest`; README, CHANGELOG.

**Verification** RED: 2 errors and 2 failures in the new tests, then `test --full test_upgrade` OK (84.3s). Worker `check --jobs 4`: `All checks passed. (211s)`. Not verified: a real closed terminal (SIGKILL of the target release stands in), macOS, Windows.

**Deviations.** The hint is on both refusals, since a half-upgraded tree has no lock file. A stale marker drops itself when HEAD moved or the tree is clean. Doctor exits 1 for a stopped upgrade.

**Discoveries and limits.** The ignored local price override cannot be restored after SIGKILL.

**Follow-ups** (task ids). RV-289 (INS-032, P3).

## Implementation notes (worker)

Reachable: a normal `.ravdo/ravdo upgrade` or `doctor`, for releases holding this change.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. CDR candidates: none.
