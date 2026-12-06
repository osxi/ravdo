---
id: doc-cir-195
title: 'CIR-0195: RV-275: a failed upgrade prints the same restore command as an interrupted one'
type: other
created_date: '2026-12-06'
---

# CIR-0195: RV-275: a failed upgrade prints the same restore command as an interrupted one

Worker: codex gpt-6.1-sol medium.

Status: done 2026-12-06 · Tasks: RV-275 · Decisions: CDR-0013 (applied) · Commits: 49da8a9

**Scope / outcome.** A failed migration, file write or rejected commit before the upgrade commit prints the same restore command as an interrupted upgrade (run from any directory: `git -C <root>`), and puts back the ignored price override; before, only a malformed migration said anything, with a relative `git restore . && git clean -fd`.

**Changes** (significant only). `upgrade.py`: ordinary exceptions inside the mutation boundary become a refusal with their message, and an uncommitted failure goes through the new `report_restore`, shared with `report_stop`. Tests for malformed and raising migrations, a write failure and a rejected commit; README, CHANGELOG.

**Verification** RED: 3 failures and 1 error in the new cases. GREEN: `test --full` of test_upgrade, test_migrations, test_install OK (128.8s); worker `check --jobs 4`: `All checks passed. (214s)` after one lint fix. Not verified: macOS, Windows, a real closed terminal.

**Deviations.** Any exception before the commit is caught and reported, not only migration errors; no tracked file is restored automatically.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: any `.ravdo/ravdo upgrade` that fails before its commit, for releases holding this change.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. Launched by hand: Codex 0.172 stopped at an update prompt (to 0.174), which `worker launch` reports as a possible folder-trust prompt; the coordinator skipped it once, as the human chose, and sent the rendered contract. CDR candidates: none.
