---
id: doc-cir-89
title: 'CIR-0089: Cancelling a check kills job descendants in their own session'
type: other
created_date: '2026-11-25'
---

# CIR-0089: Cancelling a check kills job descendants in their own session

Status: done 2026-11-25 · Tasks: RV-86 · Decisions: none · Commits: 9151f08, f69ef76, 4ec2fd8

**Scope / outcome.** Ctrl-C during `check` kills each pending job's process group and, first snapshotting them from `/proc`, every descendant, including one that called `setsid`. The interrupt handler also closes each job's log.

**Changes** (significant only). framework/lib/ravdo/check_runner.py (`descendants`, `Job.kill`, `wait_jobs`), tests/test_check_runner.py (`CancelKillsJobs`, slow tier).

**Verification** RED: the setsid child survived before the fix. Worker `check --jobs 4`: All checks passed (300s). Coordinator `check --full` after merge failed on the new test (2 of 3 isolated runs): the killed plain child lingered as an unreaped zombie under load. Coordinator fix 4ec2fd8 waits up to 10 s and counts a zombie as gone; 4 of 4 isolated runs then passed and `worker finish` `check --full` passed. Not verified: a real terminal Ctrl-C (simulated with KeyboardInterrupt), non-Linux (the descendant walk is a no-op; only the group is killed, as before).

**Deviations.** The test raises KeyboardInterrupt from a patched sleep instead of sending a signal. The test class sat after `if __name__ == "__main__"`; moved above it in the fix.

**Discoveries and limits.** A descendant that double-forks and is reparented to init before the snapshot is missed. A `/proc` entry is not proof a process runs: zombies keep one until reaped.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 2).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 1 (coordinator test fix after a red `check --full`). Reachable: yes, Ctrl-C on any `.ravdo/ravdo check`.
