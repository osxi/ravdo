---
id: RV-10
title: '[PRC-004] Kickoff playbook and templates'
status: Done
assignee:
  - '@rv10'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P0
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-7
priority: high
type: docs
ordinal: 10000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Write kickoff.md for a new project and for an existing one, plus templates for tasks, ADRs, CDRs, CIRs and handoffs.

## Why (user value)
After install, a person can say 'run the kickoff' and end with a vision, ADRs, milestones and a seeded backlog.

## Scope
New project: interview a few questions at a time, then vision.md, charter priorities, ADR-0001 (stack and layers), milestones, 10-20 seed tasks from the task template with roadmap ids, labels, dependencies and acceptance criteria. Existing project: read-only discovery, then docs/architecture.md, retroactive ADRs, a make-check-green task, and TODOs/issues imported as tasks. Ends when `ravdo ready` is clean.

## Out of scope
A Claude Code skill wrapper (Later).

## Verification
Dogfood: ravdo's own kickoff was done this way; HU-001 runs it from scratch on a small CLI.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 kickoff.md covers new and existing projects with concrete steps and an exit condition
- [x] #2 Task, ADR, CDR, CIR and handoff templates exist and the records tool uses them
- [x] #3 The ravdo repo's own seeded backlog is consistent with the playbook
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added kickoff paths for new and existing projects, explicit ready exit criteria, five templates, and links from records/worker docs. Docs-only interpretation: record templates reference the formats already used by records new; no runtime template loading change. Reviewed current seed against the playbook; documented its larger historical size and split stack/layers ADRs rather than changing accepted records or deleting tasks. Automated RED not captured for prose-only changes. Full test with --jobs 4 exposed existing RV-52 jobs-environment failure; rerunning without that optional flag. Fresh installation exercise remains RV-25 and requires RV-2. Final verification and CIR draft are in reports/rv-10-handoff.md.

Verification: test --full completed with 117 tests, OK (exit 0); records check printed records: clean; ready exited 0 with no board problems. ADR/CDR/CIR reference layouts manually compared against the existing records generator. No application UI changed and no shot command is configured; rendered documentation and scratch-project kickoff remain unverified.
<!-- SECTION:NOTES:END -->
