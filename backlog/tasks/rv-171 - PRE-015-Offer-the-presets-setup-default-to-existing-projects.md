---
id: RV-171
title: '[PRE-015] Offer the preset''s setup default to existing projects'
status: Done
assignee:
  - '@rv171'
created_date: '2026-11-26T03:47:00Z'
updated_date: '2026-12-26T02:25:45Z'
field_updated_at:
  status: '2026-12-26T02:25:45.840Z'
  assignee: '2026-12-26T01:47:52.570Z'
  labels: '2026-12-26T00:41:29.107Z'
  content: '2026-12-26T02:25:45.840Z'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 168000
workflow_history:
  - at: '2026-12-26T01:47:52Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T02:25:45Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A new project records its preset's setup command in `ravdo.toml` at `init`. A project installed before presets had a setup default never gets it and is not told. Point such a project at the setup command its preset offers, without changing its `ravdo.toml`. Start in `framework/docs/process/presets.md` ("Setup defaults").
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 In a project that recorded a preset with a setup default and has no setup command, doctor prints the line to add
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
2026-12-25 coordinator: approved by the human in batch 18. Claude sonnet medium, launched after RV-133 lands (same doctor code).

Launched rv171: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged in a593b60. In a project that recorded a bundled preset with a setup default and has no setup key, doctor prints the line to add under [commands]. It changes neither ravdo.toml nor the exit status.

Checked: check --full on the merged result; hosted CI; by hand in a real install with the python preset: the line appears, works when pasted, and is then gone. Not tried: a project installed by an old release and then upgraded. A preset adapter's default is not offered (Known limitations in presets.md).

Reachable: yes, through doctor, from the next release. No CDR candidates, no CIR needed, no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
