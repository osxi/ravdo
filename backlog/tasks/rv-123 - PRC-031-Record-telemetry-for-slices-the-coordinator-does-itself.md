---
id: RV-123
title: '[PRC-031] Record telemetry for slices the coordinator does itself'
status: Done
assignee:
  - '@rv123'
created_date: '2026-11-09 01:12'
updated_date: '2026-11-13 01:26'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
references:
  - >-
    backlog/tasks/rv-25 -
    HU-001-Human-check-install-into-a-scratch-project-and-run-a-kickoff.md
priority: low
type: feature
ordinal: 120000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 human run 2026-11-08: the coordinator did RT-1 itself (allowed by delegation.md, 'do it yourself when it is a few lines'), so there was no worker to harvest and telemetry has no attempt for it; timings only carry task null. The same project's two-worker wave (RT-2, RT-3) harvested attempts and outcomes correctly. Telemetry suggest (RV-15) therefore never sees small inline slices.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A slice the coordinator implements on main records an attempt (or an outcome-only record marked coordinator) tied to its task id
- [x] #2 telemetry suggest either uses or explicitly excludes coordinator slices, and the docs say which
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided 2026-11-12: coordinator slices are recorded with source coordinator and excluded from telemetry suggest by default; docs say so.

Wave 4 2026-11-12: claude sonnet high (worker rv123).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0063. telemetry coordinator <ID> records a coordinator slice; suggest excludes it. Reachable from a fresh start: yes, one CLI command after an inline slice. Follow-ups RV-145, RV-146.
<!-- SECTION:FINAL_SUMMARY:END -->
