---
id: decision-cdr-49
title: 'CDR-0049: The base branch moves only to a commit that passed the full check'
date: '2026-12-23'
status: accepted
---

# CDR-0049: The base branch moves only to a commit that passed the full check

Status: accepted

**Context.** `worker finish` merged into the base branch and then ran `check --full`. After a failure the bad merge stayed, and the next finish merged on top of it, although `AGENTS.md` and the README promised a check first. The check also occupied the main checkout for minutes, which held back claims and board edits. RV-33 took the order from a manual checklist; no record weighed it.
**Decision.** Finish merges, runs `setup` and `format`, and checks in a temporary worktree, then fast-forwards the base branch to the commit that passed.
- If the base branch moved meanwhile, finish merges again. When the result differs from the checked commit only in board or records files, the quick steps are enough. Any other difference gets one more full check; a second such move stops finish.
- A conflict is resolved in that worktree, not in the main checkout.
- Single ignored files are copied in and `setup` makes the rest, so that no job is weaker there than in the main checkout.
**Rationale.** A failure needs no undo, and nothing unchecked can be pushed or built on.
**Alternatives.** Roll back on failure: rewrites a branch the human may have committed to meanwhile. Print an undo command and refuse the next finish: leaves the bad merge until someone acts. A full check after every move: a claim during the check would cost minutes. A merge queue: out of scope.
**Consequences.** Each finish pays for a checkout and a `setup`, which may need the network. A project whose check relies on an ignored folder needs a `setup` command that makes it. A board commit made during the check is judged by the quick steps only, not by the project's own jobs.
**Evidence.** `test_worker_land.py`, `test_worker_land_moved.py`, `test_worker_two_repositories_stops.py`.
**Links.** RV-381, ADR-0009 (point 6, the order of pushes, is unchanged)
**Acceptance.** The order and the rule for a moved base branch were decided by the human on 2026-12-23, before the launch; recorded on RV-381.
**Update 2026-12-24.** The human accepted the two details that went beyond that decision: a conflict is resolved in the temporary worktree, and single ignored files are copied into it.
