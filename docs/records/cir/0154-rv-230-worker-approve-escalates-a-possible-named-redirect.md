---
id: doc-cir-154
title: 'CIR-0154: RV-230: worker approve escalates a possible named redirect'
type: other
created_date: '2026-11-28'
---

# CIR-0154: RV-230: worker approve escalates a possible named redirect

Worker: claude sonnet high (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-230 · Decisions: CDR-0010 (proposed) · Commits: see branch feat/rv-230-named-redirect

**Scope / outcome.** `grep -e {v}>o -e /etc/passwd`, allowed before, now escalates (exit 3): any
unquoted `{...}` that starts a word and touches `<` or `>` escalates a line the policy would allow.

**Changes** (significant only). `approvals.py`: `NAMED` pattern and `named_redirect()`; the `>&-`
splitting moved into `spaced()`, shared with `tokenize()`. Tests in `test_approvals.py` (policy and
pane exit 3); `worker-approvals.md`; CHANGELOG.

**Verification** RED: 16 failures. GREEN: 12 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (454s)`; coordinator `check --full`: `All checks passed.
(311s)`. Live bash 5.2.37 read `secretfile` through `grep -e {v}>o -e secretfile`. Seeded
differential: 46,904 lines, 0 differences (125 with the check disabled). Not verified: a live
approval prompt, zsh, older bash, macOS.

**Deviations.** Named redirects are recognized and escalated, not modeled (CDR-0010). Harmless
`ls {v}>o` now escalates; `{1}>o` escalates too.

**Discoveries and limits.** Deny rules still read `{v}` as a word. The policy reads `#` comment
text as words, so an allow rule `python3 *` allows `python3 #x`. For RV-232, the `live_globs`
redirect guard is untouched and a test expects deny beside `{v}>`.

**Follow-ups** (task ids). PRC-088 (RV-238), PRC-089 (RV-239).

## Implementation notes (worker)

Reachable through normal `worker approve`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. CDR-0010 proposed; task carries
review-debt for the human to accept or supersede it.
