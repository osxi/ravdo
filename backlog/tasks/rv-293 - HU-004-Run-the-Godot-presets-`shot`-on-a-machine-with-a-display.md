---
id: RV-293
title: '[HU-004] Run the Godot preset''s `shot` on a machine with a display'
status: Done
assignee: []
created_date: '2026-12-13T23:39:00Z'
updated_date: '2026-12-27T16:39:26Z'
field_updated_at:
  content: '2026-12-27T16:39:26.240Z'
  status: '2026-12-27T16:39:26.240Z'
labels:
  - P2
  - size-S
  - lane-human
milestone: m-6
dependencies: []
priority: medium
type: human
ordinal: 290000
workflow_history:
  - at: '2026-12-27T16:39:26Z'
    from: To Do
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-126.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `.ravdo/ravdo shot` on a real Godot 4 project leaves PNG frames under `reports/shot/`.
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
On 2026-12-27 the human allowed the coordinator to run this lane-human check itself on a machine with a virtual display (xvfb) and Chromium installed with apt, in throwaway projects only, and to close it when the criterion is met.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
On 2026-12-27 .ravdo/ravdo shot in a small Godot 4.7.2 project wrote 30 PNG frames under reports/shot/. The coordinator opened one: it shows the drawn scene, and the first, middle and last frames differ. The display was virtual (Xvfb, software OpenGL); a physical display and a GPU were not tried. No code change, so no worker, handoff or CIR.
<!-- SECTION:FINAL_SUMMARY:END -->
