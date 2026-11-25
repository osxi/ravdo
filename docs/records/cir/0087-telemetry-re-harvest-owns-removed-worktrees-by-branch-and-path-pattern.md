---
id: doc-cir-87
title: 'CIR-0087: Telemetry re-harvest owns removed worktrees by branch and path pattern'
type: other
created_date: '2026-11-25'
---

# CIR-0087: Telemetry re-harvest owns removed worktrees by branch and path pattern

Status: done 2026-11-25 · Tasks: RV-157 · Decisions: none · Commits: c223137, af77b43

**Scope / outcome.** `telemetry harvest --all` now recomputes attempts whose worktree was removed by `worker finish`/`close`. A transcript is owned when its recorded branch names one of this project's tasks, its cwd no longer exists, and the path either has a part equal to the checkout's name or sits under the parent of a live linked worktree. Paths only filter; nothing about them is stored.

**Changes** (significant only). `Settings.owns_removed` (telemetry/settings.py), `sources.peek_branch` and the `sessions()` fallback (telemetry/sources.py), harvest wiring, tests/test_telemetry.py.

**Verification** RED with the harvest wiring removed, GREEN on test_telemetry (26 tests). Worker `check --jobs 4`: All checks passed (309s). `worker finish`: `check --full` All checks passed (98s). Real data: after the batch, the coordinator ran `telemetry harvest --all` (38 sessions, 35 records); RV-155 and RV-130, whose worktrees were removed, now have records with the time split (and RV-44 context).

**Deviations.** Branch alone is not enough: the existing decoy fixture shares a branch with another cwd, so the path pattern is required.

**Discoveries and limits.** Worktree layouts that neither contain the checkout's name nor sit beside a live worktree are still missed (RV-162). Post-push CI could not be read: no `gh` on this machine and the repo is private.

**Follow-ups** (task ids). RV-162.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 1).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, via `telemetry harvest --all`.
