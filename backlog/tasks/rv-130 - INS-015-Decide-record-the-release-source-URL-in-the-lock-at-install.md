---
id: RV-130
title: '[INS-015] Decide: record the release source URL in the lock at install'
status: Done
assignee:
  - '@rv130'
created_date: '2026-11-09 04:09'
updated_date: '2026-11-25 04:21'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-5
priority: medium
type: human
ordinal: 127000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-5 (CDR candidate). doctor's newer-release check needs a URL source in .ravdo/lock.json, but init and install.sh always record source=local, so a fresh install prints 'skipped' until upgrade --from <url>. Recording the checkout's origin URL changes lock contents that ADR-0002 keeps path-free; a URL may embed credentials or a home path. Needs a human decision and a CDR first.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A CDR records the decision: record the origin URL (with credentials stripped and filesystem paths skipped) or keep local
- [x] #2 If recorded: a fresh install.sh install from a clone of a tagged remote makes doctor print the newer-release or up-to-date line instead of skipped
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
Claimed 2026-11-24: claude sonnet medium. Implement CDR-0005.

Launched rv130: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0078 (docs/records/cir/0078-install-records-a-cleaned-origin-url-as-the-lock-source.md).
<!-- SECTION:FINAL_SUMMARY:END -->
