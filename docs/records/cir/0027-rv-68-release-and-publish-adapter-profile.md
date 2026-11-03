---
id: doc-cir-27
title: 'CIR-0027: RV-68 release and publish adapter profile'
type: other
created_date: '2026-11-02'
---

# CIR-0027: RV-68 release and publish adapter profile

Status: done 2026-11-02 · Tasks: RV-68 · Decisions: ADR-0007 · Commits: merge of feat/rv-68-release-adapter

**Scope / outcome.** `release plan|publish|conformance` over a selectable adapter (`[release] adapter`, default local plan-only). Publishing needs explicit authorization; adapter selection never implies it. Doctor reports the adapter.

**Changes** (significant only). release.py, release_conformance.py, ravdo-release-local plugin, docs release-adapters.md.

**Verification** check --full green (49s) after a clean merge. Not verified: real publishing services, Windows. Worker: codex gpt-6.1-sol high.

**Deviations.** Host rejects unauthorized publish before capability negotiation; 120s timeout, no retry.

**Discoveries and limits.** Authorization is a caller attestation, not identity. RV-26 stays the human release decision.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)
