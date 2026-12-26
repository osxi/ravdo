---
id: RV-301
title: '[PRE-041] The Godot preset does not lint with a gdtoolkit 3.x from PATH'
status: Done
assignee:
  - '@rv301'
created_date: '2026-12-16T18:03:00Z'
updated_date: '2026-12-26T01:23:51Z'
field_updated_at:
  status: '2026-12-26T01:23:51.483Z'
  assignee: '2026-12-26T00:43:29.072Z'
  labels: '2026-12-26T00:41:28.169Z'
  content: '2026-12-26T01:23:51.483Z'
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
  - at: '2026-12-26T01:23:51Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-291.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with gdlint 3.x on PATH, `lint` runs the pinned 4.x spec or fails in one line naming the version found
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-25 coordinator: approved by the human in batch 18. Codex gpt-6.1-sol medium. The human waived seeing the diff, on the same terms as RV-133. Behavior: a gdlint or gdformat 3.x on PATH is passed over for the pinned spec through uvx; without uvx the command fails in one line that names the version found. A 4.x, or a version that cannot be read, is used from PATH as before. The resolve output that doctor shows agrees with what runs. Tests use stub tools, no network.

Launched rv301: provider codex, model gpt-6.1-sol, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged in 051d22d. The Godot preset passes over a gdlint or gdformat 3.x on PATH and runs the pinned 4.x through uvx; without uvx, one line names the version found. A 4.x or an unreadable version is used from PATH as before, and doctor shows the same tool that runs.

Checked: check --full on the merged result; hosted Linux CI green; by hand with a real gdtoolkit 3.5.0, with and without uvx. The coordinator read the whole Codex diff. Not verified: macOS CI, whose job got no runner.

Reachable: yes, through lint, format and check of a Godot project, from the next release. CDR candidate: recorded as a dated update line in CDR-0019, which had named this task. No CIR needed; no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
