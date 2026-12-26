---
id: RV-405
title: >-
  [DOC-008] The vision says which state survives a new machine and which does
  not
status: Done
assignee: []
created_date: '2026-12-25T18:19:35Z'
updated_date: '2026-12-26T01:23:52Z'
field_updated_at:
  content: '2026-12-26T01:23:52.405Z'
  status: '2026-12-26T01:23:52.404Z'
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
  - at: '2026-12-26T01:23:52Z'
    from: To Do
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Pillar 3 says that claims, handoffs, records, lessons and telemetry survive a `/clear`, a crashed agent or a new machine. Git ignores `reports/` and `telemetry/`, so handoffs and telemetry survive the first two but do not reach a new clone. Somebody who moves to another machine loses the handoffs and the cost history without a warning. The default is to correct the text. Making handoffs or telemetry travel would be a feature with privacy questions of its own, and is not part of this task.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Pillar 3 of `docs/product/vision.md` names what travels with the repository and what stays on one machine, and agrees with `.gitignore`
- [x] #2 README and the guide make no claim that handoffs or telemetry reach another machine through git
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
2026-12-25 coordinator: approved by the human in batch 18. The coordinator does it.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Commit b9ff572, by the coordinator. Pillar 3 of the vision says that the board with its claims, the records and the lessons reach a new machine once pushed, and that handoffs and telemetry stay on the machine that made them, as .gitignore has it. README and the guide say the same.

Checked: check --full of the merge 051d22d, which contains it; hosted Linux CI green. No CIR needed; no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
