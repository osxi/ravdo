---
id: RV-326
title: >-
  [PRC-149] Worker approve denies a denied command on a line refused for other
  syntax
status: Done
assignee: []
created_date: '2026-12-21 17:09'
updated_date: '2026-12-22 17:05'
labels:
  - P2
  - size-M
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 323000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-312.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git push ${REMOTE}`, `git push &` and `(git push)` get verdict deny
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
