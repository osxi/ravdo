---
id: decision-cdr-57
title: 'CDR-0057: Boards may offer a claim verb'
date: '2026-12-26'
status: accepted
---

# CDR-0057: Boards may offer a claim verb

Status: accepted

**Context.** RV-404: `worker launch` claimed a task only through Backlog.md's `task edit`, so on the flat-files and sqlite boards nothing was claimed.
**Decision.** The board protocol gets an optional verb, `claim <id> <assignee> [note]`: In Progress, with the assignee and the note in the task's `body`, in one write. Repeating a claim changes nothing. Both bundled non-Backlog.md boards list it. For a board that neither lists it nor is Backlog.md, launch prints a `board update-status` line and says that it records no assignee.
**Rationale.** One write leaves no half-made claim. The assignee stays in the body, so the task shape gets no new field.
**Alternatives.** A required verb, which breaks existing plugins; an assignee field in the task shape.
**Consequences.** The verb is public from v0.7.0 on. An automatic claim also needs `path` from `get`.
**Evidence.** `test_worker_claim_boards.py`; live launches with headless workers on both boards.
**Links.** RV-404
**Acceptance.** Accepted as built by the human 2026-12-26.
