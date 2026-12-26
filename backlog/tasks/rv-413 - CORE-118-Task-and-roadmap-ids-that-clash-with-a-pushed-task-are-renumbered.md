---
id: RV-413
title: '[CORE-118] Task and roadmap ids that clash with a pushed task are renumbered'
status: Done
assignee:
  - '@rv413'
created_date: '2026-12-26T14:55:48Z'
updated_date: '2026-12-26T17:51:10Z'
field_updated_at:
  status: '2026-12-26T17:51:10.869Z'
  assignee: '2026-12-26T16:38:53.509Z'
  content: '2026-12-26T17:51:09.924Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-11
dependencies:
  - RV-410
  - RV-411
priority: medium
type: feature
ordinal: 410000
workflow_history:
  - at: '2026-12-26T14:55:48Z'
    status: To Do
  - at: '2026-12-26T16:38:53Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T17:51:09Z'
    checked: {ac: [1, 2, 3, 4, 5, 6], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T17:51:10Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A task made in two clones under one id ends with two ids.

## Why (user value)
Why: user. Part of RV-401. Tried with Backlog.md 2.0.5: both clones make RV-2, git merges without a conflict because the titles differ, and then `task list` exits with an error and RV-2 is refused as ambiguous. Its `backlog doctor --fix` renumbers, but reports text references for a person and does not know which copy was pushed.

## Scope
The sync step calls record and task renumbering. Backlog.md and flat-files boards: the pushed task keeps its id; the unpushed one gets the next free id, with file name, dependencies, references and roadmap id. Milestones are not renumbered.

## Out of scope
Tasks in progress: their id was pushed with the claim, so it never changes.

## Verification
Failing tests first, with the two-clone fixture; one live try against the pinned Backlog.md, by the coordinator if the sandbox has no network.

## Decisions
The human, 2026-12-26: an opt-in `[policy]` key, off by default; the clone that pushes second renumbers its own unpushed ids and their references, pushed ids never change; both layouts (workflow in the same repository or a separate one); the key is refused on the sqlite board and when `push_after_integrate` is false. The design record of the first slice (RV-401 A) fixes names and interfaces; read it first. CDR-0049 (nothing lands unchecked), ADR-0009, ADR-0010.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Tasks made in two clones with the same id end with different ids on both boards, and the pushed one is unchanged
- [x] #2 Dependencies, record links and text references in unpushed work follow the renumbered task; a reference that cannot be attributed is listed, never guessed
- [x] #3 Two tasks with the same roadmap id end with different ones, by the same rule
- [x] #4 Finish and launch print each change as old id -> new id
- [x] #5 Two clones that each add a record or a task merge without a stop in a generated file such as docs/records/README.md
- [x] #6 Merging a branch forked before a Renumbered: commit rewrites the old id in the branch's own lines, or lists them (RV-411's proposed CORE-121, ADR-0012 point 6)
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
Approved by the human on 2026-12-26 (batch 19, all waves, Claude only). Slice RV-401 E: claude opus medium. Records that follow the answers in the task land as accepted; anything beyond them is proposed with review-debt.

From RV-411: renumber.run(cfg, base) needs the merge committed and a clean tree, and raises renumber.Stopped or AdapterError; print both Outcome lists. Put task clashes in the same references/rewrite pass and the same commit: in a second pass, lines the first one rewrote would count as written with the pushed item in view.

Launched rv413: provider claude, model opus, effort medium.

Coordinator, live with Backlog.md 2.0.5 in two throwaway clones: task list failed before the renumbering and works after it; the pushed task is unchanged; dependency and text followed; a later task edit kept the renamed file. CDR candidates (the verb's payload, the Renumbered-from lines) dismissed: they carry out ADR-0012 points 6 and 7 and are documented in plugins.md and records.md.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
With shared_main on, an unpushed task, roadmap or record id that another clone pushed first gets the next free one in one commit; dependencies, links and text in unpushed lines follow, unclear lines are listed, the records index merges without a stop, and branches forked before a renumbering follow it through Renumbered-from lines. Finish, launch and worker commit print old -> new; the join with RV-412 is tested with a real clash (launch stops, commit shares, launch under the new id). Merge a7f50df; check --full green (399s), Linux CI green. Live with Backlog.md 2.0.5: OK. No CIR, no follow-ups; limits are under Known limitations.
<!-- SECTION:FINAL_SUMMARY:END -->
