---
id: doc-cir-108
title: 'CIR-0108: Codex cache writes count in telemetry cost'
type: other
created_date: '2026-11-25'
---

# CIR-0108: Codex cache writes count in telemetry cost

**Title:** Telemetry prices reported Codex cache writes once

**Scope / outcome.** RV-166 completes CIR-0098's deferred Codex pricing: cumulative `cache_write_input_tokens` populate `tokens.cache_write`. Ordinary input excludes reads and writes, preventing double pricing. Missing write counts preserve prior behavior.

**Changes.** Codex parser, context/harvest/report regression coverage, telemetry store documentation. No dependencies or record fields added.

**Verification.** RED captured with three failures; GREEN across all eight telemetry modules in full mode. Final fast check recorded above. No live provider data verified.

**Deviations.** Aggregate writes use the existing short-write rate; no TTL inference.

**Discoveries and limits.** Previously stored attempts need re-harvesting. Missing prices retain existing unknown-cost behavior.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)
