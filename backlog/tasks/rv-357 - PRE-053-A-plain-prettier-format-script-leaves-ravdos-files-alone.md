---
id: RV-357
title: '[PRE-053] A plain prettier format script leaves ravdo''s files alone'
status: To Do
assignee: []
created_date: '2026-12-23 17:09'
labels:
  - P3
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 354000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-353.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in a new node project whose format script is `prettier --write .`, `.ravdo/ravdo format` changes no file under `.ravdo/`
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
