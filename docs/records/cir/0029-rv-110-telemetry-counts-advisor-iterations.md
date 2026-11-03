---
id: doc-cir-29
title: 'CIR-0029: RV-110 telemetry counts advisor iterations'
type: other
created_date: '2026-11-02'
---

# CIR-0029: RV-110 telemetry counts advisor iterations

Status: done 2026-11-02 · Tasks: RV-110 · Decisions: none · Commits: merge of feat/rv-110-advisor-telemetry

**Scope / outcome.** Harvest sums advisor_message iterations per advisor model; attempt records carry `advisor` only when used; report adds advisor_tokens and cost_usd, and tokens now includes advisor tokens.

**Changes** (significant only). telemetry sources.py, harvest.py, prices.py, report.py; AdvisorTest; telemetry-store.md.

**Verification** check --full green (57s), clean merge. Not verified: live harvest of real logs; cost accuracy vs billing. Worker: claude sonnet high.

**Deviations.** Added a minimal cost_usd column since no cost existed (RV-74 builds on it). Cache writes priced at the 5-minute rate, so cost is understated.

**Discoveries and limits.** Existing attempt records harvested before this change still lack advisor tokens; re-harvest to fix.

**Follow-ups** (task ids). RV-74, RV-75, new cache-write 1h task.

## Implementation notes (worker)

## Integration notes (coordinator)
