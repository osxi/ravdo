---
id: RV-254
title: '[PRC-101] Worker approve allows a sed substitution that only edits the output'
status: Done
assignee: []
created_date: '2026-11-29 03:01'
updated_date: '2026-12-22 17:05'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 251000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-244.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `sed -n 's/a/b/p' notes.txt` is allowed while `s/a/b/w o` and `s/a/b/e` still escalate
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
