---
id: doc-cir-69
title: 'CIR-0069: RV-77 Stale-lock recovery in the board SDK lock'
type: other
created_date: '2026-11-24'
---

# CIR-0069: RV-77 Stale-lock recovery in the board SDK lock

Status: done 2026-11-24 · Tasks: RV-77 · Decisions: none · Commits: 4cfc074

**Scope / outcome.** A `.board.lock` directory left behind by a killed writer blocked every later write to a board built on `ravdo.board_sdk`. `Board.lock()` now reclaims a lock directory older than `STALE_LOCK_SECONDS` (60, the human's answer) and tolerates a lock already removed when it releases.

**Changes** (significant only). framework/lib/ravdo/board_sdk.py (`STALE_LOCK_SECONDS`, `reclaim_stale`), tests/test_board_sdk_lock.py (new).

**Verification** RED: test_board_sdk_lock failed (no `STALE_LOCK_SECONDS`). GREEN: it passes, and `test --full` of test_board_sdk_lock, test_flat_files and test_board_backend is OK. Worker `check --jobs 4`: All checks passed. Coordinator `worker finish` `check --full`: All checks passed (90s). Not verified: a real killed process; staleness was simulated by aging the directory's mtime.

**Deviations.** Staleness is judged by age alone, not by whether the holder is still alive. Two waiters that reclaim at the same moment can race; the window is tiny and needs a stale directory. A holder whose critical section runs past 60s could lose its lock, and the `lock()` docstring says so. The records lock is unchanged.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None filed. The optional pid-liveness check stays in the handoff.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, through `Board.lock()` in every SDK board, including the bundled flat-files backend.
