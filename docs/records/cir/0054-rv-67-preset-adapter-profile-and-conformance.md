---
id: doc-cir-54
title: 'CIR-0054: RV-67 Preset adapter profile and conformance'
type: other
created_date: '2026-11-08'
---

# CIR-0054: RV-67 Preset adapter profile and conformance

Status: done 2026-11-08 · Tasks: RV-67 · Decisions: ADR-0007, CDR-0002 (proposed) · Commits: merge of feat/rv-67-preset-profile (board conflict resolved by hand)

**Scope / outcome.** Presets have a protocol-1 adapter profile: `capabilities` plus `describe {name}` -> `{preset, config}`. The bundled TOML presets are served by `ravdo-preset-toml`, in process or as an executable. `init --preset` also takes a bring-your-own executable path or a `ravdo-preset-<name>` plugin; its result is validated like a TOML file and refused before anything is written. `ravdo preset conformance [name|path]` checks known keys, command values, that describe changes nothing, init loading, merge order (defaults < preset < answers, through install's writer) and project-file ownership, plus the shared ADR-0007 checks. Doctor reports the preset recorded at init without calling adapters.

**Changes** (significant only). presets.py (profile, selection, recorded-preset header); preset_conformance.py (new); plugins/ravdo-preset-toml (new); dispatch.py and cli.py (`preset` builtin); install.py (two lines); doctor.py (presets entry); presets.md and adapters.md; tests/test_preset_profile.py (22 tests) and an independent synthetic preset fixture; two doctor-wording assertions updated.

**Verification** RED (import error) then GREEN; worker test --full 48 modules OK. check --full green (47s) after merge. After merge, every bundled preset passes conformance 9 of 9, including RV-17's godot. Not verified: conformance inside an installed project (where the AGENTS.md half of the ownership check is "not checked"), Windows.

**Deviations.** No config.DEFAULTS change: the `# Preset:` header comment is the record (CDR-0002). A TOML preset's file stem must now be a simple name. Init-time describe runs in a scratch directory when the target does not exist yet.

**Discoveries and limits.** The bundled `ravdo-preset-toml` now shows in doctor's plugin list. RV-17's helper-file convention (`presets/<name>/`) still needs a line in presets.md (RV-127).

**Follow-ups** (task ids). RV-134 (no-argument conformance for a path-selected adapter), RV-56 (optional license findings field, existing), RV-127 (helper files doc, existing).

## Implementation notes (worker)

Worker: claude opus high; accepted first pass.
