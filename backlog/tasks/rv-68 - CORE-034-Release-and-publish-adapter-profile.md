---
id: RV-68
title: '[CORE-034] Release and publish adapter profile'
status: In Progress
assignee:
  - '@claude'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-03 01:57'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
priority: high
ordinal: 68000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 release/publish gap: define a plan/publish profile under ADR-0007 after acceptance, distinct from the RV-26 human release decision. Provide a local plan-only default and BYO executable path; never infer authorization to publish from adapter selection.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Local default and synthetic BYO adapters pass plan-only, explicit publish authorization, failure and result conformance; tests perform no external publication and doctor reports the selected adapter.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort high (wave 3, 2026-11-02)
<!-- SECTION:NOTES:END -->
