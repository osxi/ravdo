---
id: RV-24
title: '[DOC-001] README quickstart and CONTRIBUTING'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
labels:
  - P1
  - size-M
  - lane-docs
milestone: m-7
dependencies:
  - RV-2
  - RV-10
priority: medium
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
README: what ravdo is, install in one minute, kickoff, a wave, upgrade, FAQ; CONTRIBUTING: ravdo develops itself, how to run waves on this repo.

## Why (user value)
A stranger on GitHub can get from the README to a running kickoff.

## Scope
Written last against the working tool; every command in the README is run once for real.

## Out of scope
A docs site.

## Verification
A doc test extracts the README's commands and checks each names a real ravdo command.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 README quickstart works from a clean directory
- [ ] #2 CONTRIBUTING explains the self-hosted workflow
- [ ] #3 A test checks README commands exist
<!-- AC:END -->
