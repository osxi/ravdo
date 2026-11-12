---
id: doc-cir-60
title: 'CIR-0060: RV-137 finish keeps main for every conflicted task file'
type: other
created_date: '2026-11-11'
---

# CIR-0060: RV-137 finish keeps main for every conflicted task file

Status: done 2026-11-11 · Tasks: RV-137 · Decisions: none · Commits: this commit (coordinator on main)

**Scope / outcome.** `worker finish` on a branch that carries several tasks resolves every conflicted `backlog/tasks/` file in main's favour and names each one. Before, it handled only the branch's own task file, so RV-75/74/76 stopped finish.

**Changes** (significant only). `worker_finish.keep_main_task_file` matches any `backlog/tasks/` path, and still leaves the merge open when any other file conflicts. One sentence in delegation.md (Task-file owner). The test fixture now takes several task files.

**Verification** RED: the new two-file test failed with "unmerged paths". GREEN: `test test_worker_finish` OK, then `check --full`: All checks passed.

**Deviations.** Done by the coordinator, not a worker. It is a small slice in a file no running worker owned.

**Discoveries and limits.** Any task file is resolved, not only those claimed by the same agent, because the board's assignee is free text that finish does not read. Under the RV-125 rule, task files belong to the coordinator either way.

**Follow-ups** (task ids). None.
