---
id: RV-59
title: '[CORE-026] Shared adapter transport and conformance harness'
status: In Progress
assignee:
  - '@claude'
created_date: '2026-10-31 02:43'
updated_date: '2026-10-31 04:05'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-49
ordinal: 59000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Implement the common adapter profile proposed in ADR-0007 after acceptance. Preserve ADR-0005 command dispatch and ADR-0006 board wire compatibility; add shared capability negotiation, error handling and reusable scratch-project conformance. RV-49 inventory: common profile / board gap.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Named and explicit-path adapters pass shared tests for capabilities, protocol mismatch, malformed JSON, unknown verbs, errors and no silent fallback; board conformance still passes.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude opus, default effort (wave 2026-10-30)
<!-- SECTION:NOTES:END -->
