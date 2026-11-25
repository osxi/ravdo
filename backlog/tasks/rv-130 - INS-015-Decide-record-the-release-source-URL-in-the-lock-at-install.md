---
id: RV-130
title: '[INS-015] Decide: record the release source URL in the lock at install'
status: To Do
assignee: []
created_date: '2026-11-09 04:09'
updated_date: '2026-11-25 03:37'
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
- [ ] #2 If recorded: a fresh install.sh install from a clone of a tagged remote makes doctor print the newer-release or up-to-date line instead of skipped
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Decided by the human 2026-11-24: record a cleaned network origin URL (https userinfo, query and fragment stripped; file paths and local remotes stay local). CDR-0005 accepted. AC #2 is ready for a worker.
<!-- SECTION:NOTES:END -->
