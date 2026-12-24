---
id: RV-381
title: '[PRC-166] A slice that fails the full check does not stay on main'
status: Done
assignee:
  - '@rv381'
created_date: '2026-12-24T03:15:19Z'
updated_date: '2026-12-24T06:06:48Z'
field_updated_at:
  status: '2026-12-24T06:06:48.172Z'
  assignee: '2026-12-24T04:39:31.828Z'
  content: '2026-12-24T06:06:48.172Z'
  labels: '2026-12-24T06:06:48.172Z'
labels:
  - P1
  - size-M
  - lane-process
  - review-debt
milestone: m-4
dependencies:
  - RV-377
  - RV-378
priority: high
type: feature
ordinal: 378000
workflow_history:
  - at: '2026-12-24T03:15:19Z'
    status: To Do
  - at: '2026-12-24T04:39:31Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T06:06:48Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The base branch moves only to a commit that passed `check --full`.

## Why (user value)
Why: user. Two reviewers found this independently. `finish` merges into the base branch, then runs `check --full`. After a failure the bad merge stays, with no undo command shown, and the next `worker finish` merges on top of it. `AGENTS.md` says the full check runs before every merge to main, and the README says a branch merges only after a passing check. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project.

Honest limit: the failure was forced. No saved finish log shows a failed full check in this repository, so it is a broken promise rather than a frequent event here. Second benefit: today `finish` occupies the main checkout for the whole check (221 to 908 s in the saved logs), which holds back claims and board edits.

## Scope
Merge, format and check in a temporary worktree, then fast-forward the base branch. It needs `setup` there and a rule for a base branch that moved meanwhile. RV-33 built today's order from a manual checklist; no record weighs checking before main moves, so propose a CDR.

- `integration.md` has the coordinator resolve conflicts in the main checkout: say where that happens now.
- Keep the separate workflow repository (ADR-0009) and the resume after a stop working.
- While in the docs: `automation-audit.md` still lists reading CI after a push as "to automate (RV-143)", though `finish` does it.

Reproduce: `test = "grep -q GOOD state.txt"`, `format = "true"`, and a branch that changes the file to `BAD`. `finish` exits 1 and main holds `BAD`; a second, harmless branch then merges too.

## Out of scope
A merge queue.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
A CDR for the new order, proposed by this slice. ADR-0009 point 6 for the order of pushes.

## Open questions
- [x] Check before main moves (A), roll back on failure (B), or print an undo command and refuse the next finish (C)? A (human, 2026-12-23).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After a failed check --full the base branch is at its earlier commit
- [x] #2 After the worker corrects the slice, finish completes it
- [x] #3 AGENTS.md, the README and integration.md describe the order that the code uses
- [x] #4 The commit that lands is the tree that was checked, formatting changes included; when only board or records files changed on the base branch meanwhile, the new merge gets the quick steps instead of a second full check
- [x] #5 The full check in the temporary worktree runs every job that it runs in the main checkout, the leak check with its local patterns included; a test proves it with a synthetic pattern
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 16 approved by the human 2026-12-23: provider claude, model opus, effort high, wave 3, merged last.

Decided (human, 2026-12-23): if the base branch moved during the check and only board or records paths changed, merge again and rerun just the quick steps, then land. Any other change gets a new merge and a new full check once; if the base moves again, stop with a message. Claims and board edits on main may therefore continue during a check.

The temporary worktree lacks files that git ignores. leak_check.py skips itself when leak-patterns.local.txt is absent, which would silently weaken a push gate. Find every ignored file or folder that check, setup, telemetry or resume reads from the main checkout (telemetry/, reports/check/result.json, tool caches) and say how each is handled.

The CDR for the new order follows the human's decisions and may be written as accepted. The coordinator probes a synthetic project before the merge: failed check, corrected rerun, moved base (board-only and code), conflict, resume after a stop, linked workflow repository.

Launched rv381: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: worker finish merges, runs setup and format, and checks in a temporary worktree; main moves only by fast-forward to the commit that passed. Merge db334ed. Checked: check --full green, Linux CI green; the coordinator ran the real command in synthetic projects: failed check, corrected rerun, another slice after a failure, conflict, board-only and code moves, a kill during the check, an ignored local file. It then landed itself and RV-380 here, with a board commit made during its check. Not run by the coordinator: a linked workflow repository (tests cover it), macOS. CDR-0049. For the human to judge (review-debt): conflicts are resolved in the temporary worktree, and single ignored files are copied into it. Reachable: every worker finish.
<!-- SECTION:FINAL_SUMMARY:END -->
