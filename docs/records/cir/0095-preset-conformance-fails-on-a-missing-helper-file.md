---
id: doc-cir-95
title: 'CIR-0095: Preset conformance fails on a missing helper file'
type: other
created_date: '2026-11-25'
---

# CIR-0095: Preset conformance fails on a missing helper file

Status: done 2026-11-25 · Tasks: RV-159 · Decisions: none · Commits: d7108a6, 4c7cc03

**Scope / outcome.** `ravdo preset conformance` has a new `helper files` check: each `.ravdo/presets/<name>/<tool>` a preset's command tables call must exist in the bundled presets directory or beside a path-selected preset, and a failure names the path.

**Changes** (significant only). framework/lib/ravdo/preset_conformance.py (`helpers`, `helper_files`), framework/docs/process/presets.md, tests/test_preset_profile.py.

**Verification** RED: `[] != ['helper files']`; GREEN on test_preset_profile and test_presets under `--full`. Worker `check --jobs 4`: All checks passed (350s). `worker finish`: `check --full` passed. Coordinator: `preset conformance` for godot, node, python and generic each passed 10 of 10, including `helper files`. Not verified: an executable adapter with helpers beside it (code path present, untested); Windows.

**Deviations.** A separate check, so the failure is distinct from `command values`. Helper paths containing spaces or quotes are not matched.

**Discoveries and limits.** None beyond the above.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 4).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `.ravdo/ravdo preset conformance [name|path]`.
