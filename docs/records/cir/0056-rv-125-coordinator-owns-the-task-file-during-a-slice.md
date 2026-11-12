---
id: doc-cir-56
title: 'CIR-0056: RV-125 Coordinator owns the task file during a slice'
type: other
created_date: '2026-11-11'
---

# CIR-0056: RV-125 Coordinator owns the task file during a slice

Status: done 2026-11-11 · Tasks: RV-125 · Decisions: none · Commits: 19ec865, merge 1413ccf

**Scope / outcome.** During a running slice only the coordinator edits the task file (claim, criteria, status). Workers put notes and criteria results in the handoff. `worker finish` no longer stops on the claim-note versus worker-note conflict that hit RV-121 and RV-122.

**Changes** (significant only). `worker_finish.keep_main_task_file`: if the merge conflicts only in the task's own `backlog/tasks/<id> - *` file, finish keeps main's version, commits the merge and says the worker's edit was dropped (it stays on the branch). A conflict in any other file still stops finish. Rule added to delegation.md (Claiming after launch), the worker contract and the AGENTS block.

**Verification** Worker: RED captured (finish rc 1, unmerged paths), two new finish tests, `check --jobs 4` green. Coordinator: `worker finish RV-125` ran `check --full`: All checks passed.

**Deviations.** Provider/model/effort: claude/sonnet/medium, recorded in the wave claim commit f20bfe5 rather than task notes, per this rule.

**Discoveries and limits.** The path pattern is Backlog.md's; other board backends keep task state outside git, so they never conflict here. A real Backlog.md task-file conflict was not reproduced; the test uses a synthetic file at the same path.

**Follow-ups** (task ids). None.
