---
id: doc-cir-179
title: 'CIR-0179: RV-262: an interrupted upgrade says how to restore the project'
type: other
created_date: '2026-11-29'
---

# CIR-0179: RV-262: an interrupted upgrade says how to restore the project

Worker: claude sonnet medium.

Status: done 2026-11-29 · Tasks: RV-262 · Decisions: CDR-0013 (accepted 2026-11-29) · Commits: f6cd75d, 0a10cea

**Scope / outcome.** `upgrade` and `--sync-agents` ended by Ctrl-C, SIGTERM or SIGHUP print how to restore the tree before the commit, or keep the commit and name the index repair after it.

**Changes** (significant only). `upgrade.py`: `report_stop`, `restore_command`, local price put-back, `run_target` with signal forwarding; `InterruptedUpgradeTest`; README, CHANGELOG.

**Verification.** RED 9 failures; related suites `--full` OK; worker `check --jobs 4`: `All checks passed. (481s)`. Pseudo-terminal runs with old and new installed sides. Not verified: macOS, Windows.

**Deviations.** The ignored price override is put back automatically; longer restore command; parent waits for the target.

**Discoveries and limits.** `subprocess.call` SIGKILLs its child on Ctrl-C. A closed terminal shows nothing. Older installs get the parent fix one upgrade later.

**Follow-ups** (task ids). RV-274 (INS-030, P3), RV-275 (INS-031, P3).

## Implementation notes (worker)

Reachable by a normal `.ravdo/ravdo upgrade` (or `--sync-agents`) to a release holding this change. The installed side's part applies from the following upgrade on.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (282s); pushed. Hosted CI passed. CDR-0013 proposed and review-debt set: the human should judge the automatic put-back of the ignored price override (an exception to the approved "print, do not restore") and the waiting installed side.
