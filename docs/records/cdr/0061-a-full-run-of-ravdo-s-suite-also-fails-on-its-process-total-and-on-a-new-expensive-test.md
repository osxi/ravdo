---
id: decision-cdr-61
title: 'CDR-0061: A full run of ravdo''s suite also fails on its process total and on a new expensive test'
date: '2026-12-30'
status: accepted
---

# CDR-0061: A full run of ravdo's suite also fails on its process total and on a new expensive test

Status: accepted

This record supersedes CDR-0032.

**Context.** The full suite went from 1137 to 941 CPU s with RV-402 and was back at about 1500 before
the wall limit of 420 s showed anything. The number of processes a run starts repeats within 0.2%. Time
does not: the same two modules took 32 s on a cool processor and 39 s on a warm one.

**Decision.**

1. *Unchanged from CDR-0032, for every project:* `[check.suite_limit]` is off by default and fails a
   run only when `CI` is unset, the test job had every CPU, and other processes used at most 10% of
   the CPU time, read from `/proc/stat`. Otherwise `check` prints why it did not fail.
2. *ravdo's own limits* go from 180 to 175 s (fast) and from 420 to 392 s (full): the time of the test
   job inside `check` plus 15%, rounded down.
3. *Process budget.* A complete full run of ravdo's suite fails when it starts more processes than
   measured plus 3%: 90,278. The fast number is 42,231; a fast run over it passes, since every
   fast test runs again in `check --full` before main moves.
4. *Expensive tests.* A full run also fails when one test takes more than 9.5 s of wall time or of CPU
   time and is not on a list of fifteen known ones, which may only shrink.
5. Points 3 and 4 are judged under the rules of point 1. A coverage run is never judged. The process
   total is also not judged when other programs start more than 5 processes a second and, at that
   rate, started all of the excess. What is over a budget but not failed is written with the reason to
   `reports/check/test.log` only; `check` itself does not show it.
6. The CPU of the whole suite is printed and not limited.

The human decided on 2026-12-29 that a breached process budget fails `check --full` right away, and
the 15% and 3%. **Failing on an expensive test, not only naming it, is new here:** `check` hides the
log of a job that passes, so nobody would see the name.

**What the 15% is added to.** The limit is judged on the test job inside `check`.

| 15% added to | Full: measured | Full limit | Fast: measured | Fast limit |
| --- | --- | --- | --- | --- |
| the direct run at d6f533c | 325.2 s | 373 s | 130.3 s | 149 s |
| the test job in `check`, end state | 337.0, 345.8 s; mean 341.4 | 392 s | 152.8 s | 175 s |

The human chose **the test job**. The two full checks and the fast one ran
right after each other, so the processor was warm, as it is in daily work. With the first pair the
fast check failed on the idle machine, on time alone (152.8 s of 149 s), and the slower full check had
7% left. The price: the fast limit falls by only 5 s and the full one by 28 s, so the process
budget, not the time, is what will show slow growth.

**Only ravdo's own test runner, not a feature.** The budget lives in `tests/suite_budget.json` and
`tests/suite_budget.py`; there is no new `ravdo.toml` key. The counter covers the whole machine and
exists only on Linux, and it says something only about a suite that, like this one, spends its time
starting processes. Few projects have such a suite. A public key would be hard to take back, and
per-test limits for users exist already (CDR-0030).

**Measurements.** Idle four-core machine, 4 jobs, by the coordinator. The baseline is from CIR-0264.

| | Baseline, 5bba20a | b90b7d9 | With RV-435, d6f533c | End state, with this change |
| --- | --- | --- | --- | --- |
| Fast: wall | 146.8, 148.6 s | 137.9 s | 130.3 s | 141.8 s |
| Fast: CPU | 499, 507 s | 467 s | 477 s | 522 s |
| Fast: processes | 40,884, 40,864 | 40,830 | 40,903 | 41,001 |
| Full: wall | 425.1, 429.4 s | 325.3 s | 325.2 s | 338.6 s |
| Full: CPU | 1492, 1510 s | 1125 s | 1204 s | 1254 s |
| Full: processes | 102,919, 102,940 | 87,630 | 87,475 | 87,649 |
| Full: lines covered | 15,334 of 16,075 | 15,382 of 16,123 | 15,412 of 16,153 | 15,413 of 16,153 |
| Full: branches covered | 5,063 of 5,496 | 5,066 of 5,500 | 5,073 of 5,508 | 5,074 of 5,508 |
| Fast: coverage | not measured | not measured | not measured | 14,573 of 16,138 lines, 4,790 of 5,508 branches |

The end state is not slower than d6f533c by its code: run side by side on two long modules, the old and
the new runner took the same time in three of three rounds (32, 39 and 39 s). The processor was warm.

Distance to the goals, in the end state: fast 141.8 s against 60 s, full 338.6 s against 120 s, and 1254
CPU s for the full suite (522 for the fast one) against 400. RV-432 and RV-437 are deferred; if one lands,
lower the numbers again.

The 9.5 s limit has to name a test that takes 10 s. In three full runs the slowest time of a test was up
to 1.4 times its fastest. So every test that took more than 7.3 s in one of the last two runs is listed:
fifteen tests, 7.6 to 17.6 s. The slowest test that is not listed took 7.2 s, 24% under the limit.

Shown in real full runs: 4,000 extra processes failed an idle run (91,648 of 90,278). Beside a coverage
run, a check took 551 s and counted 104,399 processes; it passed and said that other processes used 37% of
the CPUs. Two full checks in a row passed on the idle machine.

**Consequences.** A change that adds more than about 2,600 processes to the full suite must save them
elsewhere or lower other costs; raising a number needs a new decision. Passing runs pay nothing for the
count: it is read twice, and needs no root. Over the budget, the runner waits 4 s to measure other
programs. A burst of processes that ends before the suite does can fail an idle run. As in CDR-0032,
slow disk or network is not detected, and hosted CI and macOS judge nothing.

Alternatives not taken: failing the fast tier too (the human's decision names `check --full`); counting
only the suite's own processes (needs root, or a namespace that changes how the tests run); a limit on
the suite's CPU (varies too much); raising a limit, moving tests to the full tier, or cached or
selective results (ruled out by the human).

**Update 2026-12-31 (RV-437, decided by the human).** RV-437 landed, so the process budgets are lower: 86,370
for a full run and 39,062 for a fast one. That is the count of one idle run each on 5564563 (83,855 and
37,925; before, 87,649 and 41,001) plus 3%, so a change may now add about 2,500 processes to the full suite.
The limits of 175 s and 392 s stay, since no time was saved that a run can show: 339.6 s full and 144.1 s
fast, against 338.6 and 141.8 s.

**Links.** RV-436, RV-338, RV-408, RV-417, RV-427, CDR-0030, CDR-0031, CDR-0032, CIR-0261, CIR-0264

**Acceptance.** Accepted as proposed by the human on 2026-12-31 (interactive decision, RV-436), with the measurements
above as evidence: 175 s and 392 s, both process budgets, and failing on a new expensive test.
