---
id: decision-cdr-32
title: 'CDR-0032: Suite time limits fail only an uncontended run'
date: '2026-12-22'
status: superseded
---

# CDR-0032: Suite time limits fail only an uncontended run

Status: superseded

**Context.** RV-338: the human set 120s fast and 300s full for ravdo. A busy machine or a slower hosted runner must not fail a check.
**Decision.** `[check.suite_limit]` (off by default) fails a run over its limit only when `CI` is unset, the test job had every CPU, and other processes used at most 10% of the CPU time, read from `/proc/stat`. Otherwise `check` prints why it did not fail.
**Consequences.** Hosted CI and macOS never enforce a limit, and neither does a run with `--jobs` below the CPU count. Slow disk or network is not detected and can fail an otherwise idle run. Alternatives not taken: the load average (lags, and counts the check itself), CPU shares alone (miss other load).
**Links.** RV-338, CIR-0249
**Acceptance.** Accepted as built by the human 2026-12-22 (interactive decision after merge).
**Update 2026-12-31.** RV-436: superseded by CDR-0061, which the human accepted on 2026-12-31. Its rules for when a limit fails a run still hold there.
