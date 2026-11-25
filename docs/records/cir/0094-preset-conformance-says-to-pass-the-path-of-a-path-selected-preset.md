---
id: doc-cir-94
title: 'CIR-0094: Preset conformance says to pass the path of a path-selected preset'
type: other
created_date: '2026-11-25'
---

# CIR-0094: Preset conformance says to pass the path of a path-selected preset

Status: done 2026-11-25 · Tasks: RV-134 · Decisions: none · Commits: e1b3e62, 60d182f

**Scope / outcome.** When no-argument `ravdo preset conformance` cannot resolve the recorded preset, it now adds that init records only the preset name and says to retry with `ravdo preset conformance <path>`. init still records the name only, so no machine path reaches ravdo.toml.

**Changes** (significant only). framework/lib/ravdo/preset_conformance.py, framework/docs/process/presets.md, tests/test_preset_profile.py (installed-project regression: the error, the guidance, then a passing retry with the path).

**Verification** RED: "pass its path" absent from stderr. GREEN on test_preset_profile and test_presets under `--full`. Worker `check --full --jobs 4`: All checks passed (340s). After the coordinator's `worker refresh`, `worker finish`: `check --full` passed. Not verified: Windows.

**Deviations.** Took the criterion's "says to pass its path" option instead of persisting the adapter path, to keep paths out of the config.

**Discoveries and limits.** The worker was told to rebase for the RV-135 trial and reported stale instead (CIR-0093).

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: codex gpt-6.1-sol effort medium (batch 2026-11-25, wave 3).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `.ravdo/ravdo preset conformance` in a project initialized with `--preset <path>`.
