---
id: RV-390
title: '[CORE-106] Find out whether the worker sandbox can work on macOS'
status: To Do
assignee: []
created_date: '2026-12-24T03:15:27Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: spike
ordinal: 387000
workflow_history:
  - at: '2026-12-24T03:15:27Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A record says whether the worker sandbox is supported on macOS, supported with limits, or not.

## Why (user value)
Why: security. On macOS the default launch refuses, so a user there runs workers with their own permissions. Claude Code's documentation says its Bash sandbox runs on macOS with nothing to install. The design here leans on bubblewrap and a held `commondir` file, so the settings must be probed there, not assumed.

## Scope
Probe on a real Mac with a signed-in Claude Code, with synthetic files only: writes outside the worktree and to the shared git files, credential files and the home folder (hidden on Linux, CDR-0045), the network, and ordinary work (edit, commit, `check`). The human has a Mac for this (2026-12-23); agree with them how the probe is run there.

## Out of scope
Shipping macOS support: that is a follow-up if the record says so.

## Verification
Each hold is tried with and without the settings, so that a refusal is shown to come from them.

## Decisions
ADR-0008, CDR-0035, CDR-0045.

## Open questions
- [x] How does the probe run on the Mac: the human runs a prepared script, or an agent session on that machine? Answer (2026-12-25): an agent session that the human starts on the Mac, with a prompt the coordinator writes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A record accepted by the human says supported, supported with limits, or not supported, with the probe results for each hold
- [ ] #2 The record names each setting or design step that depends on Linux, and what macOS does instead
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
