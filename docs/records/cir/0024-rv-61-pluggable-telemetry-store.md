---
id: doc-cir-24
title: 'CIR-0024: RV-61 pluggable telemetry store'
type: other
created_date: '2026-11-02'
---

# CIR-0024: RV-61 pluggable telemetry store

Status: done 2026-11-02 · Tasks: RV-61 · Decisions: ADR-0007 · Commits: merge of feat/rv-61-telemetry-store

**Scope / outcome.** One selector (`[telemetry] store`, default `jsonl`) now serves timing, harvest, outcomes and reports; JSONL and a synthetic BYO store pass shared load/append conformance; doctor reports the store.

**Changes** (significant only). telemetry/store.py selector, ravdo-telemetry-jsonl plugin, conformance suite, docs telemetry-store.md.

**Verification** check --full green (55s). Not verified: live provider logs, Windows, crash transactions. Worker: codex gpt-6.1-sol high.

**Deviations.** Store key optional to avoid a config migration; 5s per executable call.

**Discoveries and limits.** Ruff absent from PATH in worktree; worker used a cached copy.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)
