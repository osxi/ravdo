---
id: doc-cir-65
title: 'CIR-0065: worker launch claims the task on main'
type: other
created_date: '2026-11-21'
---

# CIR-0065: worker launch claims the task on main

Status: done 2026-11-21 · Tasks: RV-138 · Decisions: none · Commits: 41ff39f, 70c210e, merge 97325bb

**Scope / outcome.** After the worker starts, `worker launch` claims the task on the base branch: In Progress, assignee `@<name>`, a note with provider, model and effort, in one commit of the task file alone. When it cannot (main not on the base branch, task file dirty, board edit fails, no task path from the board), launch still succeeds, prints the reason and the old manual claim line. The automation-audit claim row is now automated.

**Changes** (significant only). `worker.claim`: the task file comes from the board `get` verb's new optional top-level `path` (relative, must be a file inside the project); the edit runs through the board passthrough with stdin closed. `stdin` parameter on `plugins.run`, `Backend.passthrough` and `backlog_md.passthrough`; `backlog_md.task_path`. plugins.md documents the optional `path`; delegation.md describes the claim.

**Verification** Worker: RED captured for the claim, the closed stdin (timed, after a first test that was not a real RED) and the board path; `check --jobs 4` unpiped green (37s). Coordinator: `worker finish RV-138` ran `check --full`: All checks passed (47s). Not verified: a live Herdr launch with the real Backlog.md CLI; the first wave-5 launch checks it.

**Deviations.** One review round (stdin and board path), so corrections = 1; accepted is after_rework once RV-82 lands the new values. The path sits beside `task` in the `get` result because the task shape rejects unknown keys: an additive, optional board contract change for the v0.2.0 CHANGELOG (RV-129). Provider/model/effort: claude/sonnet/medium.

**Discoveries and limits.** The worker's foreground `check` hung twice before the review round; it did not reproduce afterwards. The likely cause was a fake board reading inherited stdin, which the fix removes; not proven.

**Follow-ups** (task ids). None new; the live launch is checked at the next launch.
