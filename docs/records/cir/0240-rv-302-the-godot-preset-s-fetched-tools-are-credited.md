---
id: doc-cir-240
title: 'CIR-0240: RV-302: the Godot preset''s fetched tools are credited'
type: other
created_date: '2026-12-22'
---

# CIR-0240: RV-302: the Godot preset's fetched tools are credited

Title: RV-302: the Godot preset's fetched tools are credited

**Scope / outcome.** ravdo's `CREDITS.md` and the preset docs name GdUnit4 and gdtoolkit with
author, license and source; `godot-tool setup` tells the project to credit GdUnit4.

**Changes** (significant only). `CREDITS.md`, `presets.md`, `godot-tool`, changelog.

**Verification.** RED then GREEN in `test_godot_preset` (full); fast check passed.

**Deviations.** Author names are kept in credits, as the task requires.

**Discoveries and limits.** The GdUnit4 addon folder carries its own `LICENSE`.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (dba3d3e): `check --full` `All checks passed. (428s)`, pushed. Worker claude
sonnet medium, first pass. The coordinator decided where the credits belong: ravdo's `CREDITS.md`, the
preset docs and the `setup` output. The coordinator read both upstream LICENSE files: MIT, Mike Schulze
and Pawel Lampe. No CDR candidates, no follow-ups. Not verified: the real GdUnit4 download.
