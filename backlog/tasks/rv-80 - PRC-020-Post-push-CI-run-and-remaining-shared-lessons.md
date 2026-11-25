---
id: RV-80
title: '[PRC-020] Post-push CI run and remaining shared lessons'
status: Done
assignee:
  - '@rv80'
created_date: '2026-10-31 04:42'
updated_date: '2026-11-25 05:01'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: docs
ordinal: 78000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The integration playbook ends with reading the hosted CI run for the pushed commit, and the shared lessons carry the remaining generic ones.

## Why (user value)
A CI failure after a push went unread for several pushes in the source workflow.

## Scope
Integration doc: after each push read the newest hosted run for the commit, fix or revert a failure and push the correction, treat a canceled run as superseded, skip the wait for pushes that only touch backlog or docs paths. Lessons: two parts of one task share an allowlist file and conflict on merge; keep merges full check off the busiest stretch of the machine.

## Out of scope
The workflow file itself (RV-22).

## Verification
Process-docs test pins the new sections.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 integration.md has a post-push step that reads the newest hosted run and states the failure, canceled and docs-only cases
- [x] #2 lessons.md carries the allowlist-merge-conflict and busy-machine lessons
- [x] #3 tests/test_process_docs.py pins both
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
Claimed 2026-11-24: claude haiku medium.

Launched rv80: provider claude, model haiku, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0084 (docs/records/cir/0084-integration-reads-the-post-push-ci-run-two-shared-lessons.md).
<!-- SECTION:FINAL_SUMMARY:END -->
