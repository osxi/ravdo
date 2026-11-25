---
id: doc-cir-82
title: 'CIR-0082: Telemetry derives merged, post-merge fixes and merge shape from git'
type: other
created_date: '2026-11-24'
---

# CIR-0082: Telemetry derives merged, post-merge fixes and merge shape from git

Status: done 2026-11-24 · Tasks: RV-82 · Decisions: CDR-0001 · Commits: 9310214, 799ad3d, a18834f

**Scope / outcome.** Harvest derives `merged` (commit id), `post_merge_fixes`, `regression` and the merge shape (`merge_subsystems`, `merge_hotspots`) from the base branch's first-parent history. These records have source `auto` and hold ids, counts and labels, never paths, and never replace a coordinator record. `outcome` takes `handoff_complete`, `merged` and `human_intervention`, plus `--attempt`, `--note` and `--jobs`.

**Changes** (significant only). framework/lib/ravdo/telemetry/derive.py (new), harvest.py, telemetry/__init__.py, settings.py (`telemetry.fix_subject`), config.py, doctor_checks.py, telemetry-store.md, integration.md, tests/test_telemetry_outcomes.py.

**Verification** Synthetic git repos, tests written first. `worker finish`: `check --full` All checks passed (184s). Coordinator ran `harvest --all` on this repo: `merged` matched the real merge commits for RV-91, RV-155, RV-130, RV-30, RV-127, RV-54 and RV-82. Coordinator records were kept, there were 0 post-merge fixes, and no outcome holds a path.

**Deviations.** `--attempt` is an ordinal. The fix count is its own signal, and `regression` is derived as fixes > 0. The merge shape is two signals. Legacy sources `manual` and `git` are read as coordinator and auto. `harvest --all` also derives for tasks that have stored attempts.

**Discoveries and limits.** `merge_subsystems` is empty here, because ravdo.toml configures no `telemetry.subsystems`. Older tasks' regressions refresh only on `harvest --all` (RV-160).

**Follow-ups** (task ids). RV-160. Showing the new signals in `report` belongs to RV-83.

## Implementation notes (worker)

Worker: claude opus effort medium (wave 2026-11-24). Two commits, the second registering `fix_subject` with doctor.

## Integration notes (coordinator)

CDR candidate (source values coordinator/auto with legacy aliases): dismissed. It extends CDR-0001's fields without contradicting it, and the task's scope names both values. Corrections: 0. Reachable: yes, through `telemetry harvest` and `worker finish|close`.
