---
id: doc-cir-241
title: 'CIR-0241: RV-336: the board is pruned before the public flip'
type: other
created_date: '2026-12-22'
---

# CIR-0241: RV-336: the board is pruned before the public flip

Status: done 2026-12-22 · Tasks: RV-336 · Decisions: ADR-0008

**Scope / outcome.** Coordinator slice, no code. 42 open tasks closed, five kept tasks relabeled, 11 Done
tasks archived. The ready list shows what ravdo will do, not every edge case found.

**Changes.** 15 tasks superseded by ADR-0008, with their criteria copied into RV-344. RV-329, RV-229,
RV-115 and RV-298 folded into RV-322, RV-342 and RV-346 (RV-330 was closed with RV-340). 12 closed
as won't-fix with a Known limitations line in the README, `presets.md` or `checks.md`; RV-92 the same in
`records.md`. Nine closed as speculative, and RV-88 by the human's choice. RV-133, RV-171 and RV-301 are
good-first-issue. RV-183, RV-194 and RV-293 are lane-human. `worker-approvals.md` also gained a Known
limitations section for the gaps in the superseded tasks. Merged branches deleted.

**Verification.** `ready` and `records check` are clean, archived ids still resolve, docs tests pass.
`check --full` runs with the next `worker finish`, before the push.

**Deviations.** Drained milestones (m-0, m-2, m-7, m-8, m-9) are not archived: ravdo does not read
archived milestones, so every Done task in them became a board problem. All their tasks are Done, which
is what closes them. Not all superseded criteria are must-escalate cases; RV-344's note says which.

**Discoveries and limits.** `init --name` with a non-UTF-8 byte writes nothing but shows a traceback.

**Follow-ups.** None. RV-150 stays open until CI gains macOS (RV-339).
