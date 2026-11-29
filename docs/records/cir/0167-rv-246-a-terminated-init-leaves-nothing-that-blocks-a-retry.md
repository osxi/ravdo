---
id: doc-cir-167
title: 'CIR-0167: RV-246: a terminated init leaves nothing that blocks a retry'
type: other
created_date: '2026-11-28'
---

# CIR-0167: RV-246: a terminated init leaves nothing that blocks a retry

Worker: claude sonnet medium.

Status: done 2026-11-28 · Tasks: RV-246 · Decisions: None (candidate dismissed) · Commits: 1804536

**Scope / outcome.** SIGTERM and SIGHUP during `init`, before the install commit, now run the same
undo as an error or Ctrl-C; the command can be run again.

**Changes** (significant only). `install.py`: `termination_raises`, `Terminated`, `stop_git`;
`lock.py`: status without optional locks; `TerminatedInitTest`, `SourceCommitTest`; CHANGELOG,
README.

**Verification** RED then GREEN as above; 120 and 240 signaled real runs with 0 bad; worker
`check --jobs 4`: `All checks passed. (389s)`. Not verified: Windows, macOS, real Backlog.md CLI.

**Deviations.** Git stop and lock handling go beyond the criterion; records index sync.

**Discoveries and limits.** `subprocess.run` SIGKILLs its child when an exception passes through,
leaving git lock files. Commit hooks outlive a stopped git. A closed terminal gives exit 120.

**Follow-ups.** INS-025, INS-026; RV-247 also covers a signal during the final reset.

## Implementation notes (worker)

Reachable through normal `init` (`framework/ravdo init` or `install.sh`).

## Integration notes (coordinator)

Merged with `worker finish`; the generated records index conflicted (main's side, then `records sync`); `check --full` green; pushed. CDR candidate (exit 128 plus the signal number, 5 s from SIGTERM to SIGKILL for git) dismissed: the usual Unix convention, a routine detail. Wider than the criterion: `git()` stops git with SIGTERM first and `lock.source_commit` uses `--no-optional-locks`; RV-247, RV-237, RV-236 build on the new `git()` and `termination_raises()`.
