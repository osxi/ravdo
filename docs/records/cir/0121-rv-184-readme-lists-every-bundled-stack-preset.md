---
id: doc-cir-121
title: 'CIR-0121: RV-184: README lists every bundled stack preset'
type: other
created_date: '2026-11-26'
---

# CIR-0121: RV-184: README lists every bundled stack preset

Worker: claude haiku medium (provider, model, effort).

Title: README preset sentence covers every bundled preset.
- Problem: the README named five presets; `framework/presets/` ships seven.
- Change: the sentence names all seven. `test_readme_names_every_bundled_preset` derives the list from `framework/presets/*.toml` and fails when a name is missing.
- Evidence: RED on `node`, then GREEN in fast and full runs; fast check `All checks passed. (321s)`.
- Integration: none beyond the README and test.

## Implementation notes (worker)

## Integration notes (coordinator)
