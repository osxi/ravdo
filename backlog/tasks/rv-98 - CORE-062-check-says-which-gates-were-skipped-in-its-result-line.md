---
id: RV-98
title: '[CORE-062] check says which gates were skipped in its result line'
status: In Progress
assignee:
  - '@codex'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-04 22:19'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 96000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

On a fresh project check printed 'All checks passed.' while lint and test were skipped for lack of a command. The kickoff playbook says a missing gate must not be reported as green. The final line should say what did not run.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The result line names skipped lint or test (e.g. passed, lint and test not configured)
- [x] #2 The exact 'All checks passed.' line still appears only when every configured gate ran
- [x] #3 AGENTS.md finishing text and the check tests match
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Implemented result-line reporting for every unconfigured job; unchanged exit status and complete-success wording when nothing is skipped. Updated managed AGENTS guidance and install/upgrade expectations. RED: test_check full failed on five new assertions before implementation. GREEN: test_check, test_check_runner, test_install and test_upgrade full suites passed (4 modules, 43.6s). Worker: codex gpt-6.1-sol medium.

Full check: PYTHONPATH=/tmp/rv96-tools .ravdo/ravdo check --full --jobs 4 exited 0: All checks passed. (51s). Privacy scan clean. Ruff metadata matches pinned 0.14.3; supplied via the existing temporary tool directory because system Python lacks Ruff. No follow-ups needed. CIR draft is in reports/rv-98-handoff.md; coordinator assigns the record and links it after review.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Result lines now name unconfigured jobs; complete runs retain All checks passed. Acceptance criteria verified with RED then GREEN and full check. Handoff and CIR draft: [RV-98 handoff](reports/rv-98-handoff.md#cir-draft). Coordinator review and committed CIR link remain pending; task stays In Progress.
<!-- SECTION:FINAL_SUMMARY:END -->
