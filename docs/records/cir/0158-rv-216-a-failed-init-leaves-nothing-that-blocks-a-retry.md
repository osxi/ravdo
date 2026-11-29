---
id: doc-cir-158
title: 'CIR-0158: RV-216: a failed init leaves nothing that blocks a retry'
type: other
created_date: '2026-11-28'
---

# CIR-0158: RV-216: a failed init leaves nothing that blocks a retry

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-216 · Decisions: None · Commits: see branch feat/rv-216-init-retry

**Scope / outcome.** When `init` fails or is interrupted before its install commit, it removes
`.ravdo/`, `ravdo.toml` and the files it added, restores the block files and any tracked file a
board tool rewrote, and removes a `.git` and directories it created; the same command can be run
again. A failure after the install commit keeps the commit and says so.

**Changes** (significant only). `install.py`: `write_and_commit` and `Undo` (re-raises the original
error; names any step it cannot undo); `FailedInitTest` (9 tests); CHANGELOG, README, `plugins.md`.

**Verification** RED: 6 failures. GREEN: 8 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (463s)`; real CLI runs of a missing identity (exit 1, no
folder; retry exit 0) and a post-commit hook failure; coordinator `check --full`: `All checks
passed. (157s)`. Not verified: a real Ctrl-C, Windows, macOS, the real Backlog.md CLI.

**Deviations.** Wider than the criterion: rollback also restores block files and board edits, which
otherwise block the retry. A failure after the install commit keeps `.ravdo/` (criterion not met
there; review-debt). `Undo` walks every directory under the target before the first write.

**Discoveries and limits.** After a post-commit failure the index lacks the commit's paths and ravdo
does not say `git reset` fixes it (RV-247). SIGTERM and SIGHUP are not handled (RV-246).

**Follow-ups** (task ids). INS-023 (RV-246), INS-024 (RV-247).

## Implementation notes (worker)

Reachable through normal `init`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. review-debt: the human judges whether
keeping a committed install after a later failure is acceptable.
