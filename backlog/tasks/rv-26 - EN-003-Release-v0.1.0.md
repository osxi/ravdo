---
id: RV-26
title: '[EN-003] Release v0.1.0'
status: Done
assignee:
  - '@coordinator'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-S
  - lane-core
milestone: m-7
dependencies:
  - RV-4
  - RV-22
  - RV-24
  - RV-25
  - RV-15
  - RV-21
priority: high
type: chore
ordinal: 26000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Bump framework/VERSION to 0.1.0, write the CHANGELOG, establish the migration baseline, and tag locally.

## Why (user value)
A first version people can pin to and upgrade from.

## Scope
Pushing and creating the GitHub repository are the human's decision (needs-decision).

## Out of scope
Anything after v0.1.0.

## Verification
Fresh clone passes check; the e2e upgrade test starts from this tag.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 VERSION is 0.1.0 and CHANGELOG has the entry
- [x] #2 The tag v0.1.0 exists locally
- [x] #3 The human decides when and where to publish
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-11-08: human approved tagging and pushing v0.1.0; coordinator does it on main (claude opus).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
v0.1.0 tagged at 74d711b and pushed with the human's go; VERSION, CHANGELOG, shape snapshot, README. CIR-0049.
<!-- SECTION:FINAL_SUMMARY:END -->
