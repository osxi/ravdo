---
id: RV-250
title: '[PRC-097] Changelog accept refuses while a release heading is hidden'
status: To Do
assignee: []
created_date: '2026-11-29 02:32'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 247000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-240.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with a tagged release heading hidden in a fence, `changelog accept` of the section above writes no record and names the hidden heading
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
