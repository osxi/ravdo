---
id: decision-cdr-58
title: 'CDR-0058: Boards may offer a note verb'
date: '2026-12-26'
status: proposed
---

# CDR-0058: Boards may offer a note verb

Status: proposed

**Context.** RV-406: with a separate workflow repository `worker finish` names the code commit on the task, and did so only through Backlog.md's `task edit`, so the flat-files and sqlite boards got no note and `ravdo resume` could not find the merge.
**Decision.** The board protocol gets a second optional verb, `note <id> <text>`: one line at the end of the Implementation Notes, and nothing else changed. The same note again changes nothing. Both bundled non-Backlog.md boards list it; a board without it behaves as before.
**Rationale.** `claim` sets In Progress, so it would reopen a Done task, and `update-status` takes no text.
**Alternatives.** `claim` with a note; a required verb, which breaks existing plugins; text on `update-status`, which changes a required verb.
**Consequences.** Public from v0.7.0 on. The Python SDK gains `note_task` and `annotated`. Extends CDR-0057.
**Evidence.** `test_board_commands.py`; the `note` conformance check.
**Links.** RV-406, CDR-0057
**Acceptance.** Pending the human: it goes beyond the answers given for batch 19.
