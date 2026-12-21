---
id: doc-cir-218
title: 'CIR-0218: RV-305: worker approve reads a separate git commit -m message as text'
type: other
created_date: '2026-12-20'
---

# CIR-0218: RV-305: worker approve reads a separate git commit -m message as text

**Scope / outcome.** `git commit -m "/api returns 404"` (also `-am /x`, `-m a -m /b`) is allowed;
before, the outside-worktree rule denied the message as a path. `git commit -F /etc/x` still denies.

**Changes.** `approvals.py`: `commit_messages()`, `COMMIT_FLAGS`. Tests in `test_approvals.py`;
`worker-approvals.md`; CHANGELOG.

**Verification** RED: 56 failures. GREEN: approvals suites under `test --full`. Differential: 36
changes, all on `git commit -m <word>` lines. git 2.47.3 sweep: no allowed line opened the outside file.
Worker `check --jobs 4`: `All checks passed. (541s)` (exit 0; the test job took 524s on a loaded machine). Not verified: zsh, a live prompt, other git versions, macOS.

**Deviations.** Conservative stop at any option not known to take no value.

**Discoveries and limits.** `--message /x` is still denied (follow-up).

**Follow-ups.** The two above.

## Implementation notes (worker)

## Integration notes (coordinator)
