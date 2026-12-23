---
id: RV-369
title: '[PRE-057] Node license findings cover pnpm, yarn and bun lockfiles'
status: To Do
assignee: []
created_date: '2026-12-23T22:08:39Z'
labels:
  - P3
  - size-M
  - lane-presets
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 366000
workflow_history:
  - at: '2026-12-23T22:08:40Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-56 reads npm lockfiles only (CDR-0043). With the licensing check on, a pnpm, yarn or bun project fails as not covered until it removes [commands].licenses.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With the check on, the locked dependencies of a pnpm, yarn or bun project are judged against the allowlist
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
