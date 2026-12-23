---
id: doc-cir-252
title: 'CIR-0252: RV-356: doctor reports an npx that does not run'
type: other
created_date: '2026-12-23'
---

# CIR-0252: RV-356: doctor reports an npx that does not run

Status: done 2026-12-23 · Tasks: RV-356 · Decisions: none · Commits: 986c1be

**Scope / outcome.** With an asdf shim and no Node.js version set, `npx` is on `PATH` but fails, so `init` skips the kickoff task and the board starts empty while `doctor` said `ok`. `doctor` now runs `npx --version` in the project and prints the reason and what to do.

**Changes.** `npx_problem` in `framework/lib/ravdo/doctor.py`, three tests in `tests/test_doctor_checks.py`, the changelog, and the Known limitations line in `docs/guide.md`.

**Verification.** RED first (one failure), then `check --full` `All checks passed. (215s)`. Run by hand on two scratch installs: the one without a Node.js version shows the notice, the one with a version shows `ok`.

**Discoveries and limits.** The first version made it a problem that fails `doctor`. That broke ten test modules and would fail projects that never use the Backlog.md CLI, so it is a notice, like a missing `npx`, and the last line still reads `doctor: clean`. The probe has a 20 second limit.

**Follow-ups** (task ids). None. Done by the coordinator, no worker.
