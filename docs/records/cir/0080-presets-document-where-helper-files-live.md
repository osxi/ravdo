---
id: doc-cir-80
title: 'CIR-0080: Presets document where helper files live'
type: other
created_date: '2026-11-24'
---

# CIR-0080: Presets document where helper files live

Status: done 2026-11-24 · Tasks: RV-127 · Decisions: none · Commits: see merge of feat/rv-127-preset-helpers

**Scope / outcome.** presets.md has a "Helper files" section. A preset's scripts live in `framework/presets/<name>/` and land at `.ravdo/presets/<name>/` on install, and `[commands]` call them as `sh .ravdo/presets/<name>/<tool>`. The Godot preset is the reference.

**Changes** (significant only). framework/docs/process/presets.md, tests/test_process_docs.py (pins the section).

**Verification** Process-docs test. `worker finish`: `check --full` passed.

**Deviations.** Documents the current behavior; no code change.

**Discoveries and limits.** Nothing checks that a helper path exists (RV-159).

**Follow-ups** (task ids). RV-159.

## Implementation notes (worker)

Worker: claude haiku effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidate (path convention with no declaration in the preset TOML): dismissed, because it writes down existing behavior. The worker's suggestion to let the preset format declare helpers isn't filed, since no preset needs it yet. Corrections: 0. Reachable: yes, as docs in every install.
