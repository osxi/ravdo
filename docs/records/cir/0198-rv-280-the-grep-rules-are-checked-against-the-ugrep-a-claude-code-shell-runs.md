---
id: doc-cir-198
title: 'CIR-0198: RV-280: the grep rules are checked against the ugrep a Claude Code shell runs'
type: other
created_date: '2026-12-06'
---

# CIR-0198: RV-280: the grep rules are checked against the ugrep a Claude Code shell runs

Worker: claude sonnet medium.

Status: done 2026-12-06 · Tasks: RV-280 · Decisions: none · Commits: bfb52c5

**Scope / outcome.** Each grep option `worker approve` reads as a flag or pattern was probed against the ugrep that a Claude Code shell runs as `grep`; every difference is safe, so the policy is unchanged and the differences are recorded.

**Changes** (significant only). `tests/test_approvals_ugrep.py` (skipped without ugrep), a `worker-approvals.md` paragraph, CHANGELOG.

**Verification** In a Claude shell `grep` is a function running the ugrep 7.8.4 built into Claude Code (`ARGV0=ugrep`, with `-G --ignore-files --hidden -I --exclude-dir=.git`); it sends `-z`, `-Z`, `--null`, `--config`, `--filter`, `--pager` and a few more to GNU grep. About 75 argument lists, ugrep function against GNU grep 3.11. Worker `check --jobs 4`: `All checks passed. (680s)`. RED not capturable (no policy change). Not verified: the zsh form of the wrapper, other ugrep versions, macOS.

**Deviations.** Recorded as docs and a test rather than escalation, since no difference lets a read through that the policy escalates.

**Discoveries and limits.** ugrep reads fewer files (ignored and binary ones skipped), orders output differently, rejects long-option abbreviations and some `-m` forms, reads no config under `ARGV0=ugrep`, and does not glob operands. `/usr/bin/ugrep` (7.4.2) is not what the shell runs.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: the policy is unchanged; the test runs under `test` when ugrep is on PATH.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. CDR candidates: none.
