---
id: doc-cir-261
title: 'CIR-0261: RV-352: the fast suite is a fifth cheaper, not under 60 seconds'
type: other
created_date: '2026-12-23'
---

# CIR-0261: RV-352: the fast suite is a fifth cheaper, not under 60 seconds

Status: done 2026-12-23 · Tasks: RV-352 · Decisions: none · Commits: 0f24479

**Scope / outcome.** The fast suite uses about 20% less CPU (476 s to 381 s, on a shared machine) and no test was removed. The 60 s goal was not reached; the human dropped it on 2026-12-23 and asked for limits that match an idle run.

**Verification.** On the idle 4-core machine the fast suite took 86.5 s and 90.9 s, and the full suite 217.5 s inside `check --full`. The limits are now 110 s and 260 s. Test ids are the same as on `main` before the merge: 1700 tests in 82 modules. Not verified: a fast run on an idle machine before the change, so the wall time saved is not known.

**Discoveries and limits.** The cost is process starts. Under load, importing `ravdo.cli` took about 385 ms of CPU, a bundled plugin 140 ms, a Python fake tool 50 ms and an `sh` fake 1 ms. A fake that starts hundreds of times should not be a Python process. Reordering or splitting modules gains almost nothing while total CPU is the bound. The worker tests now run the fake `herdr` in process; only the conformance tests start it for real.

**Follow-ups.** None.
