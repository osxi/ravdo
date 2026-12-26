---
id: RV-301
title: '[PRE-041] The Godot preset does not lint with a gdtoolkit 3.x from PATH'
status: In Progress
assignee:
  - '@rv301'
created_date: '2026-12-16T18:03:00Z'
updated_date: '2026-12-26T00:43:29Z'
field_updated_at:
  labels: '2026-12-26T00:41:28.169Z'
  content: '2026-12-26T00:43:29.072Z'
  status: '2026-12-26T00:43:29.072Z'
  assignee: '2026-12-26T00:43:29.072Z'
labels:
  - P3
  - size-S
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 298000
workflow_history:
  - at: '2026-12-26T00:43:29Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-291.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with gdlint 3.x on PATH, `lint` runs the pinned 4.x spec or fails in one line naming the version found
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-25 coordinator: approved by the human in batch 18. Codex gpt-6.1-sol medium. The human waived seeing the diff, on the same terms as RV-133. Behavior: a gdlint or gdformat 3.x on PATH is passed over for the pinned spec through uvx; without uvx the command fails in one line that names the version found. A 4.x, or a version that cannot be read, is used from PATH as before. The resolve output that doctor shows agrees with what runs. Tests use stub tools, no network.

Launched rv301: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->
