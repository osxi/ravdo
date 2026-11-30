---
id: doc-cir-186
title: 'CIR-0186: RV-276: worker approve escalates a dollar form that only zsh expands'
type: other
created_date: '2026-11-29'
---

# CIR-0186: RV-276: worker approve escalates a dollar form that only zsh expands

Worker: claude sonnet high.

Status: done 2026-11-29 · Tasks: RV-276 · Decisions: CDR-0010 · Commits: a48a4eb, 1265ab7

**Scope / outcome.** `worker approve` escalates a `$` form that zsh expands or drops and bash keeps as text; before, `sed -n p $=''-e'1e id' notes.txt` was allowed and ran `id` in default zsh.

**Changes** (significant only). `approvals.py`: `zsh_dollar()`. Tests, `worker-approvals.md`, CHANGELOG.

**Verification** RED: 38 failing cases. Six related suites green under `test --full`; worker `check --jobs 4`: `All checks passed. (189s)`. zsh 5.9: character probes; two 4000-line old/new differentials, only allow to escalate; five seeded shell differentials, 0 differing words on allowed lines zsh ran. Not verified: macOS, other zsh versions, a live prompt.

**Deviations.** Separate check instead of a wider `DOLLAR`; escalation only; looser than zsh.

**Discoveries and limits.** `$` before some non-ASCII characters was also an open allow. Only `$` forms are covered here; environment prefixes are RV-282.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve` and `worker watch` use this policy by default; installed projects get it with a release and `upgrade`. It sees only lines that prompt (RV-283).

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (173s); pushed. Hosted CI passed. CDR candidate dismissed: covered by CDR-0010 (escalate only). The human approved this slice as the 13th of batch 8.
