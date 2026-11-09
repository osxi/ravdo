---
id: RV-62
title: '[CORE-029] Pluggable check runner with shared conformance'
status: Done
assignee:
  - '@rv62'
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
ordinal: 62000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 check-runner gap: define the run profile per ADR-0007 after acceptance. Preserve quick gates, full-test selection, job cap, timeout cleanup, logs and exit status; a whole-command override alone is not conformance.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Bundled and synthetic BYO runners pass the same full/fast, concurrency-cap, timeout, failed-job and quick-gate tests; doctor reports the effective runner.
<!-- AC:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0014. Follow-ups RV-85, RV-86.
<!-- SECTION:FINAL_SUMMARY:END -->
