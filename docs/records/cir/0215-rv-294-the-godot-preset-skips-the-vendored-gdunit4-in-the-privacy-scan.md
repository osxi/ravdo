---
id: doc-cir-215
title: 'CIR-0215: RV-294: the Godot preset skips the vendored GdUnit4 in the privacy scan'
type: other
created_date: '2026-12-20'
---

# CIR-0215: RV-294: the Godot preset skips the vendored GdUnit4 in the privacy scan

**Scope / outcome.** The godot preset skips `addons/gdUnit4/` in the privacy scan, closing the RV-126 discovery (CIR-0201). **Changes.** godot.toml, one test, CHANGELOG. **Verification.** RED 2 of 20, then GREEN; `check --jobs 4`: All checks passed. **Deviations.** Preset-level skip, not scanner change. **Discoveries and limits.** Not run against the real addon (no network). **Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)
