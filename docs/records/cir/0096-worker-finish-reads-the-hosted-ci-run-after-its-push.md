---
id: doc-cir-96
title: 'CIR-0096: worker finish reads the hosted CI run after its push'
type: other
created_date: '2026-11-25'
---

# CIR-0096: worker finish reads the hosted CI run after its push

Status: done 2026-11-25 · Tasks: RV-143 · Decisions: none · Commits: 7098c35, a582d6c

**Scope / outcome.** After a policy push, `worker finish` reads the hosted runs for the pushed commit with `gh run list --commit`, polling up to 15 minutes, and prints passed, failed, canceled, or "CI was not read" with the reason (no `gh`, not signed in, no run, still running at the deadline): never a pass. A red run makes the command exit 1 after cleanup. A push touching only board, records or `docs` paths skips the wait.

**Changes** (significant only). framework/lib/ravdo/worker_finish.py (`pushed_paths`, `docs_only`, `read_ci`, `report_ci`), integration.md (Post-push CI), tests/test_worker_finish.py (fake `gh`, 11 tests).

**Verification** RED: missing `CI_POLL_SECONDS`. GREEN on test_worker_finish (56 tests). Worker `check --jobs 4`: All checks passed (128s). `worker finish`: `check --full` passed. Not verified: a real `gh` against a hosted repo (none on this machine, the repo is private); the `--json` field names and `--commit` flag come from gh docs. The finish that merged this slice ran the pre-merge code, so its own push printed no CI line; the next finish is the first live run.

**Deviations.** "Docs paths" means the board and records adapter paths plus any path with a `docs` directory part; no upstream never skips. On a red run the generic "nothing after this step ran" wording is slightly off, since cleanup did run.

**Discoveries and limits.** A project with `gh` but no hosted CI waits the full 15 minutes before "not read".

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 4).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, inside `worker finish` when `policy.push_after_integrate` is true.
