---
id: doc-cir-234
title: 'CIR-0234: RV-314: the Godot preset''s smoke fails when a scene or script fails to load'
type: other
created_date: '2026-12-21'
---

# CIR-0234: RV-314: the Godot preset's smoke fails when a scene or script fails to load

**RV-314: Godot `smoke` fails when a scene or script fails to load.** Worker claude sonnet medium. Scope:
Godot exits 0 with no `SCRIPT ERROR:` line for a missing or broken script or child scene, so
`godot-tool smoke` also scans for `Failed loading resource:` (`.tscn`, `.scn`, `.gd`) and
`Failed to load script`, and exits 1. Verification: RED then GREEN preset tests; real Godot 4.7.2
runs; worker check passed. Not verified: other Godot versions. Follow-ups: PRE-049 (RV-332), PRE-050 (RV-333).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (b59c702): `check --full` `All checks passed. (285s)`, hosted CI passed. Worker claude sonnet medium, first pass. Follow-ups RV-332 (PRE-049, script cannot attach) and RV-333 (PRE-050, non-scene resource). The scope choice (scene and script load failures only, runtime `load()` included) is recorded here, not as a CDR: it only makes `smoke` stricter. A game that probes optional scenes with `load()` instead of `ResourceLoader.exists()` now fails smoke. Not verified: other Godot versions, binary `.scn` on real Godot, projects with addons.
