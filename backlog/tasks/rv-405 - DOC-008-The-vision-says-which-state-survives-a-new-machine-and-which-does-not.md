---
id: RV-405
title: >-
  [DOC-008] The vision says which state survives a new machine and which does
  not
status: To Do
assignee: []
created_date: '2026-12-25T18:19:35Z'
updated_date: '2026-12-26T00:41:30Z'
field_updated_at:
  content: '2026-12-26T00:41:30.005Z'
labels:
  - P3
  - size-S
  - lane-docs
milestone: m-11
dependencies: []
priority: low
type: docs
ordinal: 402000
workflow_history:
  - at: '2026-12-25T18:19:35Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Pillar 3 says that claims, handoffs, records, lessons and telemetry survive a `/clear`, a crashed agent or a new machine. Git ignores `reports/` and `telemetry/`, so handoffs and telemetry survive the first two but do not reach a new clone. Somebody who moves to another machine loses the handoffs and the cost history without a warning. The default is to correct the text. Making handoffs or telemetry travel would be a feature with privacy questions of its own, and is not part of this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Pillar 3 of `docs/product/vision.md` names what travels with the repository and what stays on one machine, and agrees with `.gitignore`
- [ ] #2 README and the guide make no claim that handoffs or telemetry reach another machine through git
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
2026-12-25 coordinator: approved by the human in batch 18. The coordinator does it.
<!-- SECTION:NOTES:END -->
