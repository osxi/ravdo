---
id: doc-cir-43
title: 'CIR-0043: RV-15 telemetry suggest and the approval table'
type: other
created_date: '2026-11-08'
---

# CIR-0043: RV-15 telemetry suggest and the approval table

Status: done 2026-11-08 · Tasks: RV-15 · Decisions: CDR-0001 · Commits: merge of feat/rv-15-telemetry-suggest

**Scope / outcome.** `ravdo telemetry suggest --size S|M|L --category X [--lane x] [--scope project|user]` ranks provider/model/effort from history with one evidence column per row, backs off from size+category to size to all history below three slices, never suggests a model outside `[models] allowed`, and marks ask-first picks. wave.md tells the coordinator to pre-fill the approval table from it; approval is unchanged.

**Changes** (significant only). telemetry/suggest.py (new), telemetry/__init__.py, settings.py (harvest records the lane), cli.py help line, wave.md, tests/test_telemetry_suggest.py.

**Verification** RED then GREEN (12 tests); check --full green (44s) after merge. On this project's real history it ranks today's slices (e.g. size S CORE: codex gpt-6.1-sol medium, 3 slices, about $0.41). Not verified: a real wave approval built from it. Worker: codex gpt-6.1-sol medium; accepted first pass.

**Deviations.** Ranking is lexicographic (first pass, corrections, check-full rate, cost, wall time; unknowns last). First pass needs accepted=true and zero recorded corrections. No-history picks: S cheap/low, M standard/medium, L strong/high. Versioned Claude ids map to their allowed family alias.

**Discoveries and limits.** Older tasks lack accepted/corrections outcomes, so most history is unusable for ranking; samples are small for now.

**Follow-ups** (task ids). RV-75 (dated model ids to price keys) already covers unknown prices.

## Implementation notes (worker)

## Integration notes (coordinator)

CDR candidates: none; CDR-0001 shape preserved.
