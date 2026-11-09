---
id: RV-24
title: '[DOC-001] README quickstart and CONTRIBUTING'
status: Done
assignee:
  - '@rv24'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-docs
milestone: m-7
dependencies:
  - RV-2
  - RV-10
priority: high
type: docs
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
- [x] #1 README quickstart works from a clean directory
- [x] #2 CONTRIBUTING explains the self-hosted workflow
- [x] #3 A test checks README commands exist
- [x] #4 Quickstart says how to run ravdo from a fresh install (it is not on PATH; the entry is framework/ravdo or .ravdo/ravdo) and the first commands in order (init, doctor, kickoff)
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-01 by coordinator. Provider/model/effort: claude/sonnet/medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. README and CONTRIBUTING written with a command test. See CIR-0017.
<!-- SECTION:FINAL_SUMMARY:END -->
