---
id: RV-369
title: '[PRE-057] Node license findings cover pnpm, yarn and bun lockfiles'
status: Done
assignee:
  - '@rv369'
created_date: '2026-12-23T22:08:39Z'
updated_date: '2026-12-24T00:18:28Z'
field_updated_at:
  status: '2026-12-24T00:18:28.339Z'
  assignee: '2026-12-23T23:33:34.847Z'
  content: '2026-12-24T00:18:28.339Z'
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
  - at: '2026-12-24T00:18:28Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-56 reads npm lockfiles only (CDR-0043). With the licensing check on, a pnpm, yarn or bun project fails as not covered until it removes [commands].licenses.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With the check on, the locked dependencies of a pnpm, yarn or bun project are judged against the allowlist
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 15, 2026-12-23: verify first whether these lockfiles carry license data; if not, read the installed package metadata as the npm path does. Standard library only (ADR-0003), so no YAML dependency. A layout that cannot be listed in full, such as Yarn PnP, must fail clearly, never pass (CDR-0043).

Launched rv369: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: the Node preset's licenses command reads pnpm (5, 6, 9), yarn (1, and 2 and newer) and bun lockfiles, with licenses from the installed packages. Merge 0d9a029. Checked: check --full green; by the coordinator on real projects installed with pnpm 12, yarn 1, yarn 4 and bun (93 to 96 dependencies each, an npm alias included). Hosted CI: both Linux jobs passed, macOS was still waiting for a machine. Not verified: pnpm 5 and 6 lockfiles from a real project. No CIR: CDR-0043 and licensing.md hold it. Reachable from a fresh start: init --preset node --license-check yes, setup, check. Follow-up: RV-375 (optional packages for other systems).
<!-- SECTION:FINAL_SUMMARY:END -->
