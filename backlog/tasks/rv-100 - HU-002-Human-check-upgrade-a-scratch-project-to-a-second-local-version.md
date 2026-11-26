---
id: RV-100
title: '[HU-002] Human check: upgrade a scratch project to a second local version'
status: Done
assignee: []
created_date: '2026-11-01 15:56'
updated_date: '2026-11-26 17:48'
labels:
  - P1
  - size-S
  - lane-human
milestone: m-2
dependencies:
  - RV-4
priority: high
type: human
ordinal: 98000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

The upgrade step of RV-25 could not run because ravdo upgrade (RV-4) does not exist. After RV-4 lands, install into a scratch project, bump the framework to a second local version and run ravdo upgrade; record what is confusing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Upgrade run on a scratch project and findings recorded, each triaged into a task or dismissed
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [x] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Run 2026-11-01 by the coordinator with the human (scratch release repo with v0.1.0 and v0.1.1 carrying one migration, a changelog entry, an added file; project installed from v0.1.0).

Worked as designed: no-source check gives a clear message; --check --from reports versions and changelog and changes nothing; uncommitted edit is refused (clean tree); committed edit to a managed file is refused with the file listed; --force upgrades (9 files, migration 0001 applied, docs/upgrade-notes.md created, lock rewritten, commit "Upgrade ravdo v0.1.0 -> v0.1.1"); re-run is "up to date" with no new commit; downgrade by tag refused; self mode prints self-hosted; doctor clean and ready lists the kickoff afterward; the upgrade leaves no /tmp/ravdo-upgrade-* directories.

Findings: (1) --force does not name the files it overwrites -> RV-106. (2) check lacks a next-step command, unknown tag shows the raw git error and temp path, dirty-tree refusal hides the managed-file problem until the next round, check and upgrade word the refusal differently -> RV-107. Dismissed: none. Not exercised: a dropped framework file, a migration that raises, two tags (RV-103).

Side finding: /tmp regrew 3,647 tmp* entries from full-check runs -> RV-105.

RV-112 reconcile (2026-11-08): human check with no code: #1, #3 and #4 do not apply and stay unchecked on purpose; #2 the findings text passes the privacy scan; #5 RV-105, RV-106, RV-107 filed.

2026-11-26: stale needs-decision label removed (human); no open question in the task.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Upgrade run on a scratch project; core path and refusals behave as specified. Findings triaged into RV-106 and RV-107.
<!-- SECTION:FINAL_SUMMARY:END -->
