---
id: doc-cir-26
title: 'CIR-0026: RV-105 tests leave no temp directories'
type: other
created_date: '2026-11-02'
---

# CIR-0026: RV-105 tests leave no temp directories

Status: done 2026-11-02 · Tasks: RV-105 · Decisions: none · Commits: merge of feat/rv-105-temp-leaks

**Scope / outcome.** The test runner gives each module a private TMPDIR under one per-run directory, fails and names any leaked entries, and removes the directory afterward. Tests use support.mkdtemp() with module cleanup.

**Changes** (significant only). tests/run.py guard, tests/support.py helpers, 22 modules converted, tests/test_run.py.

**Verification** check --full green (56s) after merge; RV-61/RV-64 test modules pass the guard. Not verified: SIGKILL leaves one ravdo-tests-* dir. Worker: claude sonnet high.

**Deviations.** Cleanup is module-scoped; guard checks the private TMPDIR, not shared /tmp. One merge conflict in test_dispatch.py resolved by the coordinator.

**Discoveries and limits.** support.contain_temp() hides a leak in command_conformance.scratch() (product code).

**Follow-ups** (task ids). See handoff: fix command_conformance.scratch() leak.

## Implementation notes (worker)

## Integration notes (coordinator)
