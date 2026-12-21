---
id: RV-330
title: >-
  [PRC-152] A redirect bypasses the Codex changelog review prompt and the
  forbidden rules: the rules do not apply to a script Codex does not split, such
  as `git push 2>&1`
status: To Do
assignee: []
created_date: '2026-12-21 18:13'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: spike
ordinal: 327000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-310.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a decided and recorded answer for `git push 2>&1` and `.ravdo/ravdo changelog accept 1.0.0 2>&1` running unprompted under the shipped Codex rules, and the worker README says what the rules cover
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
