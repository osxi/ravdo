---
id: RV-105
title: '[CORE-063] Tests leave no temp directories behind; check guards against leaks'
status: Done
assignee:
  - '@claude'
created_date: '2026-11-01 19:39'
updated_date: '2026-11-09 03:59'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-3
dependencies: []
priority: high
type: bug
ordinal: 103000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The test suite leaves nothing behind in the system temp directory, and `check` fails when a run does.

## Why (user value)
On 2026-11-01 /tmp ran out of inodes (about 53,000 leaked tmp* scratch projects from test runs since 2026-10-28). Bash, checks and workers all stopped until the human cleared it by hand.

## Scope
1. Find every test that creates temp directories without removing them (mkdtemp in about 10 test files, plus helpers in tests/support.py and fixtures that create `-wt` worktree dirs) and make each clean up with `TemporaryDirectory` or `addCleanup`.
2. A leak guard: the test runner (or a `check` job) records the entries in the temp directory before and after the suite and fails with the leaked names when new ones remain.
3. Run the suite with TMPDIR pointed at a per-run directory and remove it afterward, so a crash cannot leak into the shared /tmp.

## Out of scope
Cleaning other tools temp files.

## Verification
Run the suite twice; the temp directory entry count is unchanged. A seeded leak makes the guard fail.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 No test leaves entries in the system temp directory after a full run
- [x] #2 A guard fails the run and names leaked entries when any remain
- [x] #3 Tests run under a per-run TMPDIR that is removed afterward
- [x] #4 Two consecutive full runs leave the temp entry count unchanged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet effort high (wave 3, 2026-11-02)

Worker result: tests/run.py gives each module a private TMPDIR under one per-run dir (ravdo-tests-*), fails a module that leaves entries and names them, then removes the per-run dir. Tests use support.mkdtemp() (module cleanup). Verified: two full runs under a private tmpfs /tmp left 0 entries. Open: command_conformance.scratch() leaks in product code (follow-up in reports/rv-105-handoff.md).

RV-112 reconcile (2026-11-08): #1 check --full green (56s, CIR-0026), privacy included; #3 Final Summary added with CIR-0026; #4 left unchecked: test-runner change only, no doc changed, none needed; #5 RV-109 filed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. tests/run.py gives each module a private TMPDIR and fails a module that leaks; check guards against leaks. See CIR-0026.
<!-- SECTION:FINAL_SUMMARY:END -->
