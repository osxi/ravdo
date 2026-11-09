---
id: RV-68
title: '[CORE-034] Release and publish adapter profile'
status: Done
assignee:
  - '@codex'
created_date: '2026-10-31 02:43'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
priority: high
type: feature
ordinal: 68000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 release/publish gap: define a plan/publish profile under ADR-0007 after acceptance, distinct from the RV-26 human release decision. Provide a local plan-only default and BYO executable path; never infer authorization to publish from adapter selection.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Local default and synthetic BYO adapters pass plan-only, explicit publish authorization, failure and result conformance; tests perform no external publication and doctor reports the selected adapter.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: codex gpt-6.1-sol effort high (wave 3, 2026-11-02)

Implemented the release profile under ADR-0007: optional [release] adapter selector (local default), shared host transport, executable local plan-only adapter, explicit per-plan human authorization, validated results and no automatic publication retry. Added release plan/publish/conformance commands, minimal doctor selection reporting, profile documentation and independent synthetic BYO fixtures. RED captured before implementation and for direct plan-file output. Verification: test --full --jobs 4 passed all 36 modules (77.3s); relevant release/adapter/doctor/dispatch full suites passed; standalone install full suite passed (21.6s). Default and BYO CLI conformance each passed 8/8. No external publication; worker.py untouched. Handoff: reports/rv-68-handoff.md. Coordinator retains Done and release decisions.
<!-- SECTION:NOTES:END -->
