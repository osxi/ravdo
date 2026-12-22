---
id: RV-325
title: '[PRC-148] Worker approve denies a denied command in a process substitution'
status: Done
assignee: []
created_date: '2026-12-21 17:09'
updated_date: '2026-12-22 17:05'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 322000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-312.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `cat <(git push)` gets verdict deny
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't do: superseded by ADR-0008 (permission rules and worker approve are convenience). Criteria copied into RV-344.
<!-- SECTION:FINAL_SUMMARY:END -->
