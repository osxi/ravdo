---
id: RV-102
title: '[HU-003] Human check: run the leak gate with the real private patterns'
status: Done
assignee: []
created_date: '2026-11-01 18:08'
updated_date: '2026-11-03 01:02'
labels:
  - P1
  - size-S
  - lane-human
milestone: m-7
dependencies:
  - RV-22
priority: high
type: human
ordinal: 100000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Run the repository leak gate against the real private pattern list so the history audit in RV-22 criterion 3 is actually performed.

## Why (user value)
The gate is built and tested with synthetic patterns only. Only the human holds the real identifying patterns, so only they can confirm the repo and its history are clean.

## Scope
Create the git-ignored leak-patterns.local.txt (one Python regex per line, see CONTRIBUTING.md Checks and CI), run `.ravdo/ravdo check`, and confirm the leak job runs (not skips) and passes across files, paths, messages and all-ref history. Never commit the file or its words.

## Out of scope
Changing the gate (file a task for that).

## Verification
The leak job reports ok, not skip, with the patterns file present.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 leak-patterns.local.txt exists locally and is not tracked
- [x] #2 The leak job runs and passes against files, paths, messages and all-ref history
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Human check done 2026-11-02. leak-patterns.local.txt exists locally (git-ignored, untracked). The leak gate ran, not skipped, and passed across tracked files, paths and all reachable history. check --full green (lint, leak, test), privacy scan clean. No worker handoff or CIR (human task). No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
