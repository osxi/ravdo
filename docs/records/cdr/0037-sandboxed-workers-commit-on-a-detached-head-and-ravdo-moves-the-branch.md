---
id: decision-cdr-37
title: 'CDR-0037: Sandboxed workers commit on a detached HEAD and ravdo moves the branch'
date: '2026-12-23'
status: accepted
---

# CDR-0037: Sandboxed workers commit on a detached HEAD and ravdo moves the branch

Status: accepted

**Context.** A worker on a branch needs write access to its ref, and refs cannot be opened one by one in a way that holds.
**Decision.** A sandboxed worker commits on a detached HEAD with all refs read-only. `worker finish`, `close` and `refresh` move the task's branch to it, only as a fast-forward.
**Consequences.** Before a merge by hand, run `worker refresh <ID>`, or the branch lacks the worker's commits. Alternative not taken: leave the worker's own ref writable.
**Links.** RV-343, ADR-0008
**Acceptance.** Accepted by the human 2026-12-23, before the merge (interactive decision).
