---
id: RV-26
title: '[EN-003] Release v0.1.0'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
labels:
  - P1
  - size-S
  - lane-core
  - needs-decision
milestone: m-7
dependencies:
  - RV-4
  - RV-22
  - RV-24
  - RV-25
  - RV-15
  - RV-21
priority: medium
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
- [ ] #1 VERSION is 0.1.0 and CHANGELOG has the entry
- [ ] #2 The tag v0.1.0 exists locally
- [ ] #3 The human decides when and where to publish
<!-- AC:END -->
