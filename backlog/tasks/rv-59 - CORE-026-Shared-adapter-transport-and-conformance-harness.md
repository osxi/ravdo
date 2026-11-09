---
id: RV-59
title: '[CORE-026] Shared adapter transport and conformance harness'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-49
priority: high
type: feature
ordinal: 59000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Implement the common adapter profile proposed in ADR-0007 after acceptance. Preserve ADR-0005 command dispatch and ADR-0006 board wire compatibility; add shared capability negotiation, error handling and reusable scratch-project conformance. RV-49 inventory: common profile / board gap.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Named and explicit-path adapters pass shared tests for capabilities, protocol mismatch, malformed JSON, unknown verbs, errors and no silent fallback; board conformance still passes.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude opus, default effort (wave 2026-10-30)

Shared transport framework/lib/ravdo/adapter.py and shared checks adapter_conformance.py; board_backend runs on them (lazy capability negotiation keeps ready to one process). Host tests in tests/test_adapter.py; board conformance now 17 checks, all passing. Handoff: reports/rv-59-handoff.md.
<!-- SECTION:NOTES:END -->
