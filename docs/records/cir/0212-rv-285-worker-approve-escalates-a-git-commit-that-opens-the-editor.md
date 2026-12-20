---
id: doc-cir-212
title: 'CIR-0212: RV-285: worker approve escalates a git commit that opens the editor'
type: other
created_date: '2026-12-20'
---

# CIR-0212: RV-285: worker approve escalates a git commit that opens the editor

Worker: claude sonnet high.

Status: done 2026-12-20 · Tasks: RV-285 · Decisions: CDR-0024 · Commits: 0aebe79

**Scope / outcome.** A `git commit` with no message source, which opens the editor, now escalates in `worker approve` instead of being allowed.

**Changes** (significant only). `approvals.py` message-source reason; tests in `test_approvals.py`; `worker-approvals.md`; CHANGELOG.

**Verification** RED: 74 failures, then 3 more for `-z --no-null`. GREEN under `test --full`. Stub-editor sweeps: no line that is still allowed started the editor. Differential: 1014 changes, all allow to escalate. Worker `check --jobs 4`: `All checks passed.` (one earlier run hit the `test_install` flake, RV-304). Coordinator `check --full` green at merge. Not verified: a live prompt, other git versions, macOS, zsh.

**Deviations.** Escalate rather than document (CDR-0024, accepted by the human). Stricter than git for abbreviations and canceling `--no-` words.

**Discoveries and limits.** The option sweep found `git commit -z --no-null` allowed and opening the editor; fixed in this slice.

**Follow-ups** (task ids). RV-306.

## Implementation notes (worker)

Reachable: `worker approve` and `worker watch` use this policy by default; installed projects get it on `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. The monitor did not report READY; the coordinator saw the finished handoff in the pane.
