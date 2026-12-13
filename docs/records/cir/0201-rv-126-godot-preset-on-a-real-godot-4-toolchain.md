---
id: doc-cir-201
title: 'CIR-0201: RV-126: Godot preset on a real Godot 4 toolchain'
type: other
created_date: '2026-12-13'
---

# CIR-0201: RV-126: Godot preset on a real Godot 4 toolchain

Worker: claude sonnet high.

Status: done 2026-12-13 · Tasks: RV-126 · Decisions: CDR-0017, CDR-0018 · Commits: 4ebe408

**Scope / outcome.** The Godot preset ran on Godot 4.7.2, GdUnit4 6.2.3 and gdtoolkit 4.5.0. The GdUnit4 arguments, the headless import and lint/format work as written. `test` now passes on GdUnit4 exit 101 (warnings only), and every Godot command imports the project first. `shot` frames are unverified: this machine has no display (HU-004).

**Changes** (significant only). `godot-tool`: import before `test`, `smoke`, `shot` and `run`; writes `reports/.gdignore`; exit 101 passes with a note. Three tests in `test_godot_preset.py`; CHANGELOG.

**Verification** RED 3 of 9, then GREEN. Real runs in scratch projects: `test`, `lint`, `format`, `smoke` exit 0; a failing test exits 100; a new `class_name` script after the first import passes. `shot`: exit 1, "Unable to create DisplayServer". Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` at merge. Not verified: `shot` frames and `run` in a window, other Godot versions, large projects.

**Deviations.** Exit 101 and import on every command (CDR-0017, CDR-0018, accepted by the human). Acceptance #1 met except `shot`, which the human moved to HU-004.

**Discoveries and limits.** GdUnit4 exits 0 with no tests (the human keeps that green). Godot exits 0 on a script error in `smoke`. GdUnit4's own source trips the privacy scan. Headless movie maker crashes 4.7.2.

**Follow-ups** (task ids). RV-293 (HU-004), RV-294, RV-295, RV-296.

## Implementation notes (worker)

Reachable: `ravdo init` in a Godot project picks this preset. The user installs Godot, gdtoolkit and GdUnit4 (RV-291), and `check` fails the privacy scan with GdUnit4 vendored until PRE-037.

## Integration notes (coordinator)

Merged with `worker finish`. The first `check --full` failed on a stale records README (the coordinator wrote the records during the run), then passed after `records sync`. The human decided (2026-12-13): close with `shot` on HU-004, exit 101 passes, import every time, no-tests stays green (PRE-038 not filed).
