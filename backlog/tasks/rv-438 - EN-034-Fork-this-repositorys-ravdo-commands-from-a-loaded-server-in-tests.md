---
id: RV-438
title: '[EN-034] Fork this repository''s ravdo commands from a loaded server in tests'
status: Done
assignee: []
created_date: '2026-12-31T22:40:29Z'
updated_date: '2026-12-31T22:49:37Z'
field_updated_at:
  status: '2026-12-31T22:49:37.655Z'
  labels: '2026-12-31T22:49:37.655Z'
  content: '2026-12-31T22:49:37.655Z'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-1
dependencies:
  - RV-432
priority: low
type: chore
ordinal: 435000
workflow_history:
  - at: '2026-12-31T22:40:30Z'
    status: To Do
  - at: '2026-12-31T22:49:37Z'
    from: To Do
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Tests that start this repository's ravdo command get it from a fork of a loaded process, where a test shows that it behaves as a real start.

## Why
CDR-0062 (proposed) finds a go for commands only: nine modules used 39.7% less CPU, 22.6 CPU s, which is 4.3% of the fast tier or about 6 s of its 144 s with four jobs.

## Waits for the human
Build nothing before the human accepts CDR-0062 and approves this task. The price is test code that replaces private methods of subprocess.Popen, and a forgotten import that a fork hides (CDR-0053).

## Scope
Commands of this repository's framework/ only. Adapters and test modules stay real starts, and so does everything that CDR-0062 lists under What stays real.

## Records
CDR-0062, CDR-0053, CDR-0061, ADR-0007.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The nine command modules named in CDR-0062 use at least 25% less CPU in the median of five one-job pairs on an idle machine
- [ ] #2 The isolation questions of CDR-0062 are answered by tests in the suite, with a direct fork as the control for patches
- [ ] #3 A module that a command uses but never imports still fails a test
- [ ] #4 Python 3.11, 3.14 and macOS pass in CI, with a real start wherever a fork is not supported
- [ ] #5 No test moves to the full-only tier, no suite limit is raised, and no result is cached or skipped
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Closed as won't do by the human on 2026-12-31; nothing was built, so the criteria stay unchecked. The go in CDR-0062 (accepted) is not taken up: it would save 22.6 CPU s, 4.3% of the fast tier, for test code that replaces private methods of subprocess.Popen, was tried only on Linux with Python 3.12, and hides a forgotten import in commands that load their modules on demand (CDR-0053). The prototype and its measurements stay in the coordinator's reports/profile/2026-12-29-suite-speed/rv-432/.
<!-- SECTION:FINAL_SUMMARY:END -->
