---
id: doc-cir-92
title: 'CIR-0092: check --jobs N gives each check job RAVDO_JOBS'
type: other
created_date: '2026-11-25'
---

# CIR-0092: check --jobs N gives each check job RAVDO_JOBS

Status: done 2026-11-25 · Tasks: RV-87 · Decisions: none · Commits: 61c9e02, c9f8dd7

**Scope / outcome.** `check --jobs N` now also sets `RAVDO_JOBS=N` in every job the bundled check runner starts, as `test --jobs N` already did; without a cap the job inherits the environment unchanged.

**Changes** (significant only). framework/lib/ravdo/check_runner.py (`Job` takes the cap), framework/lib/ravdo/command_conformance.py (new check), tests/test_command_conformance.py, adapters.md and plugins.md.

**Verification** RED: 4 conformance failures before the runner change; GREEN after. `test --full test_check_runner` OK. Worker `check --jobs 4`: All checks passed (311s). `worker finish`: `check --full` passed. Not verified: a third-party runner executable (documented as "should").

**Deviations.** The env is set in the bundled runner, not the host, because the runner owns process spawn (ADR-0007).

**Discoveries and limits.** A runner executable must set `RAVDO_JOBS` itself; nothing enforces it.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 3).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `.ravdo/ravdo check --jobs N`.
