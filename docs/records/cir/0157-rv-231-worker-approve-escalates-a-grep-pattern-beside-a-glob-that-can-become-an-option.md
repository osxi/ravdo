---
id: doc-cir-157
title: 'CIR-0157: RV-231: worker approve escalates a grep pattern beside a glob that can become an option'
type: other
created_date: '2026-11-28'
---

# CIR-0157: RV-231: worker approve escalates a grep pattern beside a glob that can become an option

Worker: claude sonnet high (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-231 · Decisions: None (extends CDR-0010, proposed) · Commits: see branch feat/rv-231-grep-glob-option

**Scope / outcome.** `grep /etc/passwd *` and `grep -e* -e /etc/passwd notes.txt`, allowed before
(a file named `-e` turns the path into a file argument), now escalate (exit 3).

**Changes** (significant only). `approvals.py`: `INTO_OPTION` and `Word.option`; `judge()`
escalates a grep with an option-capable glob and an unchecked pattern that `outside()` would flag,
after the outside-path check and deny rules. Tests; `worker-approvals.md`; CHANGELOG.

**Verification** Live bash 5.2.37 and GNU grep 3.11 read the outside file before the fix. RED: 19
failures. GREEN: 9 related modules under `test --full`; worker `check --jobs 4`: `All checks
passed. (453s)`; coordinator `check --full`: `All checks passed. (148s)`. Seeded differential:
the only verdict change is 79 allow to escalate; outside opens went from 39 lines to 0.

**Deviations.** The glob's position is not modeled, so safe lines like `grep -- /etc/x *` and
`grep -rn /api/ *` escalate. `grep TODO *` stays allowed.

**Discoveries and limits.** sed scripts can run commands (`1e git push`, which skips the deny
rules), read and write files; all allowed today (RV-244, P1). Other commands with an option-capable
glob (`sed -n p *`, `grep x */x`) remain open (RV-245).

**Follow-ups** (task ids). PRC-094 (RV-244), PRC-095 (RV-245).

## Implementation notes (worker)

Reachable through normal `worker approve`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Follow-up ids renumbered from
PRC-090/091 (taken) to PRC-094/095.
