---
id: RV-369
title: '[PRE-057] Node license findings cover pnpm, yarn and bun lockfiles'
status: In Progress
assignee:
  - '@rv369'
created_date: '2026-12-23T22:08:39Z'
updated_date: '2026-12-23T23:33:34Z'
field_updated_at:
  content: '2026-12-23T23:33:34.847Z'
  status: '2026-12-23T23:33:34.847Z'
  assignee: '2026-12-23T23:33:34.847Z'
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
  - at: '2026-12-23T23:33:34Z'
    from: To Do
    status: In Progress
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

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 15, 2026-12-23: verify first whether these lockfiles carry license data; if not, read the installed package metadata as the npm path does. Standard library only (ADR-0003), so no YAML dependency. A layout that cannot be listed in full, such as Yarn PnP, must fail clearly, never pass (CDR-0043).

Launched rv369: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
