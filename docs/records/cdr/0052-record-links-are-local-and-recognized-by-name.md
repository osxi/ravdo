---
id: decision-cdr-52
title: 'CDR-0052: Record links are local and recognized by name'
date: '2026-12-24'
status: accepted
---

# CDR-0052: Record links are local and recognized by name

Status: accepted

**Context.** `backlog/decisions/` and `backlog/docs/` hold one symbolic link per record, so that the Backlog.md CLI lists the records. They were 323 of the 1053 board and record files here, and `records sync` can make them again at any time.
**Decision.** Git ignores the links; `ravdo backlog`, `doctor` and `records sync` make them. An ignore pattern cannot tell a link from a file, so ravdo knows its links by name: `decision-adr-N - *.md`, `decision-cdr-N - *.md` and `doc-cir-N - *.md`. `records check` passes without links, and fails on a stale one or on an untracked real file with such a name. Only the bundled board has them.
**Rationale.** Generated files do not belong in reviews and merges. Backlog.md names its own files `decision-N` and `doc-N`, so the names never meet.
**Alternatives.** Keep tracking them; a separate link folder, which the CLI does not read; ignore both folders, which hides the user's own files.
**Consequences.** Three name patterns are reserved. A renamed record leaves a stale link in other checkouts until `records sync`. Two facts about git shaped the code: `git commit --only -- backlog` adds a file again that left the index but is still on disk, so links leave git in a commit of their own; and a branch that renamed a tracked link conflicts with its removal, so `worker finish` drops links before it reads the conflicts.
**Evidence.** `test_records.py`, `test_worker_land.py`, `test_upgrade.py`; the coordinator upgraded a copy of a real project, cloned it, and listed its decisions with the real CLI.
**Links.** RV-398, ADR-0011
**Acceptance.** The human decided on 2026-12-24 that git stops tracking the links; the names carry it out.
