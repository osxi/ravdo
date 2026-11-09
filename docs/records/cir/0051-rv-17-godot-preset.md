---
id: doc-cir-51
title: 'CIR-0051: RV-17 Godot preset'
type: other
created_date: '2026-11-08'
---

# CIR-0051: RV-17 Godot preset

Status: done 2026-11-08 · Tasks: RV-17 · Decisions: none · Commits: merge of feat/rv-17-godot-preset

**Scope / outcome.** `ravdo init` in a project with project.godot selects the godot preset (kind game) and wires format, lint, test, run, shot and smoke through a small wrapper. Game roadmap categories (GP/UX/AR/AU/CT/AC/DS/EN/HU) and the `playtest-debt` debt label come from the preset; the example rules (pure sim layer, determinism, content as data) name no specific game.

**Changes** (significant only). framework/presets/godot.toml; framework/presets/godot/godot-tool (POSIX sh wrapper: GdUnit4 headless, gdlint/gdformat skipping addons, movie-maker shots under reports/shot/); a project.godot fixture; tests/test_godot_preset.py (6 tests, fake tools on PATH). presets.py, install.py and presets.md untouched (RV-67 owns the format).

**Verification** RED (6/6 failing, init fell back to generic) then GREEN; worker test --full 48 modules OK; check --full green (54s) after merge. Not verified: real Godot, GdUnit4 or gdtoolkit; the GdUnit4 and movie-maker flags are unconfirmed, and GdUnit4 exit 101 (warnings) fails the command as written.

**Deviations.** Category labels chosen by the worker. Helper files live in `framework/presets/<name>/` and commands call them as `sh .ravdo/presets/<name>/...`; this needs no code change, since `copy_framework` copies all of framework/, but it is an unwritten convention.

**Discoveries and limits.** `test_full` is left unset (falls back to `test`); shard balancing stays project-side.

**Follow-ups** (task ids). RV-126 (real Godot toolchain run, human), RV-127 (document preset helper files after RV-67).

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass. The worker left the task file alone to avoid claim-note conflicts (RV-125).
