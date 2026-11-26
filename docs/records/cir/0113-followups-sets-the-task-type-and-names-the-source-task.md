---
id: doc-cir-113
title: 'CIR-0113: followups sets the task type and names the source task'
type: other
created_date: '2026-11-25'
---

# CIR-0113: followups sets the task type and names the source task

Status: done 2026-11-26 · Tasks: RV-165 · Decisions: none · Commits: 7bfe035

**Scope / outcome.** `ravdo followups` files each task with a type (`feature`, or the bullet's `type:`) and the description "Follow-up from <task-id>.".

**Changes** (significant only). framework/lib/ravdo/followups.py, framework/templates/handoff.md, integration.md step 10, automation-audit.md, CHANGELOG.md, tests/test_followups.py.

**Verification** RED then GREEN on test_followups under `--full`; four nearby suites under `--full` OK; filing checked on a scratch Backlog.md board. Worker `check --jobs 4`: All checks passed (239s).

**Deviations.** Types are checked against the protocol's fixed list, not the board's configuration. A handoff without a `# <task-id>: <title>` heading now files nothing.

**Discoveries and limits.** Backlog.md refuses unconfigured types per task, so a board with a different type list can still half-file or refuse a valid custom type. The `ready` warnings "has no type" on RV-171 to RV-179 remain; retyping existing tasks is out of scope.

**Follow-ups** (task ids). RV-181 (filed by this command: type feature, "Follow-up from RV-165.").

## Implementation notes (worker)

Worker: claude sonnet effort medium (approved batch 2026-11-25, wave 2).

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)
