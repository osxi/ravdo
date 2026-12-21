---
id: doc-cir-224
title: 'CIR-0224: RV-304: stop a git that was still starting when the signal arrived'
type: other
created_date: '2026-12-20'
---

# CIR-0224: RV-304: stop a git that was still starting when the signal arrived

Worker: claude sonnet medium.

Status: done 2026-12-20 · Tasks: RV-304 · Decisions: none (one CDR candidate) · Commits: 01dfc6b

**Scope / outcome.** A signal arriving while `install.git` starts its child now stops that child, closing a window that can leave `held.lock` behind.

**Changes.** `signals_held()` in `install.py`; one test; CHANGELOG.

**Verification** RED with the signal forced into the window, then GREEN; four related suites `--full` OK; `check --jobs 4`: `All checks passed.`; 360 parallel runs of the original test, no failure.

**Deviations.** Production fix; Ctrl-C included.

**Discoveries and limits.** The flake did not reproduce naturally in about 1900 runs before the fix.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: `ravdo init` and `ravdo upgrade` run their git commands through `install.git`.

## Implementation notes (worker)

## Integration notes (coordinator)
