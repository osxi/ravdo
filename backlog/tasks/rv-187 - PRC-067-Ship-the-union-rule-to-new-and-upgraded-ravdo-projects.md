---
id: RV-187
title: '[PRC-067] Ship the union rule to new and upgraded ravdo projects'
status: Done
assignee:
  - '@rv187'
created_date: '2026-11-26 18:43'
updated_date: '2026-11-27 03:26'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 184000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-180.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `ravdo init` writes a `.gitattributes` with `merge=union` for the project's changelog path and `ravdo upgrade` adds it to an existing project without touching other rules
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
Approved 2026-11-26 (batch of 12, wave 1): claude sonnet medium.

Launched rv187: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0128. init and upgrade write a managed .gitattributes block with merge=union on [project] changelog (default CHANGELOG.md, "" opts out), above existing rules. CDR candidates dismissed (existing patterns). Follow-ups RV-202, RV-203.
<!-- SECTION:FINAL_SUMMARY:END -->
