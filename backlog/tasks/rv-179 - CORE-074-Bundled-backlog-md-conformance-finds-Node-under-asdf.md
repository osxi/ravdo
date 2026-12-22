---
id: RV-179
title: '[CORE-074] Bundled backlog-md conformance finds Node under asdf'
status: Done
assignee:
  - '@rv179'
created_date: '2026-11-26 04:13'
updated_date: '2026-12-22 21:07'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 176000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `ravdo board conformance backlog-md` passes where Node's version comes only from the project's `.tool-versions`, with no environment override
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
2026-11-25 coordinator: RV-99's worker also saw test_task_fields fail once under check --jobs 4 with 'npx (Node.js) is required for the backlog CLI'; it passed alone and on rerun. Likely the same asdf Node lookup.

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W4, sonnet medium.

Launched rv179: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0247 (docs/records/cir/0247-rv-179-board-conformance-carries-the-project-s-tool-versions-into-its-scratch-project.md). No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
