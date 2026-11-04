---
id: doc-cir-37
title: 'CIR-0037: RV-111 cache-write 5m/1h split'
type: other
created_date: '2026-11-04'
---

# CIR-0037: RV-111 cache-write 5m/1h split

Status: done 2026-11-04 · Tasks: RV-111 · Decisions: None · Commits: merge of feat/rv-111-cache-split

**Scope / outcome.** Telemetry harvest keeps the 5m and 1h cache-write counts apart (`cache_write` for 5m, `cache_write_long` for 1h), and cost pricing uses the matching rate for each nonzero bucket. A missing rate gives an unknown cost rather than a wrong one. Token totals are unchanged.

**Changes** (significant only). telemetry/sources.py (split harvest for worker and advisor usage), telemetry/prices.py (per-bucket pricing), telemetry-store.md, tests in test_telemetry.py and test_telemetry_prices.py.

**Verification** check --full green (43s) after merge. Not verified: live private session logs, or a network price refresh (synthetic fixtures only). Worker: codex gpt-6.1-sol medium.

**Deviations.** Aggregate-only logs and already-stored records keep the short-rate fallback, since they carry no TTL evidence. Explicit split buckets win over the aggregate. Only nonzero buckets need a rate.

**Discoveries and limits.** Reharvesting existing logs recovers split data where present; no migration needed.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)

Task-file merge conflict resolved by keeping the worker frontmatter.
