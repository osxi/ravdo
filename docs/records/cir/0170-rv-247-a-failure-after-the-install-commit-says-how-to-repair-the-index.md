---
id: doc-cir-170
title: 'CIR-0170: RV-247: a failure after the install commit says how to repair the index'
type: other
created_date: '2026-11-28'
---

# CIR-0170: RV-247: a failure after the install commit says how to repair the index

Worker: claude sonnet medium.

Status: done 2026-11-28 · Tasks: RV-247 · Decisions: None · Commits: f678b1f, 3afc2e6

**Scope / outcome.** When `init` fails or is stopped after its install commit, it keeps the commit
and names a command that updates the index for the install's files, leaving other staged changes
alone.

**Changes** (significant only). `install.py`: `index_repair`, `Undo.name_index_repair`,
`Undo.paths`; three tests; CHANGELOG, README.

**Verification** RED 3 failures, GREEN; 8 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (360s)`; a real CLI run repaired 169 staged deletions. Not
verified: Windows, macOS, a real Ctrl-C, a signal during the reset itself, real Backlog.md CLI.

**Deviations.** init does not run the reset again itself; the path list is saved as
`ravdo-install-paths` in the git directory.

**Discoveries and limits.** `upgrade` uses the same `commit()` and names no repair.

**Follow-ups.** INS-027 (upgrade).

## Implementation notes (worker)

Yes: normal `init` (`framework/ravdo init` or `install.sh`); the message appears when the step
after the install commit fails or is interrupted.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (166s); pushed. No CDR candidate. Criterion met through its second branch (init names the repair command).
