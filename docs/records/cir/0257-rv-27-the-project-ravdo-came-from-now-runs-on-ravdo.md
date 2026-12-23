---
id: doc-cir-257
title: 'CIR-0257: RV-27: the project ravdo came from now runs on ravdo'
type: other
created_date: '2026-12-23'
---

# CIR-0257: RV-27: the project ravdo came from now runs on ravdo

Status: done 2026-12-23 · Tasks: RV-27 · Decisions: none · Commits: none (no source changed here)

**Scope / outcome.** The mature project ravdo was extracted from installed ravdo v0.3.1 beside its own workflow tooling, compared the two, then deleted the old tooling. The human ran it there; this record rests on that project's written report.

**Verification.** As reported: task files byte-identical; records byte-identical but for one header line in the generated index; same task list; after the deletion the full worktree check and CI passed, build included, with the same test ids. Not reproduced here.

**Deviations.** The baseline lint failed first, because a loose version pin had picked up a newer release. The full worktree run before the deletion was red: the old records tool rejected ravdo's index header. After a one-line fix the affected tests and CI passed, and the full run was repeated only after the deletion.

**Discoveries and limits.** Stack-specific tools stayed in the project through `[check.extra]` and plugins, with no edit in `.ravdo/`. The project keeps its own spelling check, asset audit and test runner.

**Follow-ups** (task ids). Before the next release: RV-83, RV-358, RV-359, RV-360. Later: RV-361, RV-362, RV-363.
