---
id: RV-365
title: '[PRC-163] Write a CIR only when it holds what a reader cannot find elsewhere'
status: In Progress
assignee:
  - '@rv365'
created_date: '2026-12-23 18:16'
updated_date: '2026-12-23 18:16'
labels:
  - docs
milestone: m-10
dependencies: []
priority: high
ordinal: 362000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Decision: CDR-0038. The human asked for fewer, more useful records.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The process docs, worker contract, handoff template, worker finish reminder, CONTRIBUTING and this board's Definition of Done ask for a CIR only in the cases CDR-0038 lists, and otherwise for a Final Summary with what shipped, the merge commit, how it was checked and what was not verified
- [ ] #2 A handoff says 'not needed' or gives the reason and a draft, and records new cir --from-handoff refuses a 'not needed' section with a clear message
- [ ] #3 Existing CIRs are unchanged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv365: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
