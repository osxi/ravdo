---
id: RV-171
title: '[PRE-015] Offer the preset''s setup default to existing projects'
status: To Do
assignee: []
created_date: '2026-11-26 03:47'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-S
  - good-first-issue
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 168000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A new project records its preset's setup command in `ravdo.toml` at `init`. A project installed before presets had a setup default never gets it and is not told. Point such a project at the setup command its preset offers, without changing its `ravdo.toml`. Start in `framework/docs/process/presets.md` ("Setup defaults").
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 In a project that recorded a preset with a setup default and has no setup command, doctor prints the line to add
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
