---
id: doc-cir-204
title: 'CIR-0204: RV-291: Godot preset finds gdtoolkit and names a missing GdUnit4 addon'
type: other
created_date: '2026-12-16'
---

# CIR-0204: RV-291: Godot preset finds gdtoolkit and names a missing GdUnit4 addon

Worker: claude sonnet medium.

Status: done 2026-12-16 · Tasks: RV-291 · Decisions: CDR-0019, CDR-0020 · Commits: 767db36

**Scope / outcome.** With `uvx` present, a Godot project needs only Godot installed by hand: gdtoolkit resolves itself, a missing GdUnit4 addon is named by `test` and `doctor`, and an opt-in `godot-tool setup` fetches GdUnit4 6.2.3.

**Changes** (significant only). `godot-tool`: gdtoolkit lookup, addon check, `setup`, `doctor`; `doctor_checks.godot_lines`; presets docs, CHANGELOG, tests.

**Verification** RED 7 of 19, then GREEN; with `RAVDO_NETWORK=1` the real download test passed. Scratch project with real Godot: `test` without the addon printed the one line; `setup` installed 6.2.3 and a second run left it unchanged; `test` ran one case; `lint`/`format` passed from PATH and through `uvx` offline. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: a cold PyPI download, the `wget` fallback, macOS.

**Deviations.** The addon check looks for `bin/GdUnitCmdTool.gd`, not just the folder. The real-download test is opt-in by `RAVDO_NETWORK=1`. No credits entry: ravdo vendors neither tool (RV-302).

**Discoveries and limits.** A vendored GdUnit4 still trips the privacy scan (RV-294).

**Follow-ups** (task ids). RV-301, RV-302.

## Implementation notes (worker)

Reachable: `ravdo init` in a Godot project picks this preset; `test`, `lint`, `format` and `doctor` use the new lookup; `setup` runs by path.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. The human accepted the exact pin and opt-in fetch (CDR-0019, CDR-0020).
