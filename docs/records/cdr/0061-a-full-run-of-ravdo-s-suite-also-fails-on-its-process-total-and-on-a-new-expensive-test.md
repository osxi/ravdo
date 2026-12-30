---
id: decision-cdr-61
title: 'CDR-0061: A full run of ravdo''s suite also fails on its process total and on a new expensive test'
date: '2026-12-30'
status: proposed
---

# CDR-0061: A full run of ravdo's suite also fails on its process total and on a new expensive test

Status: proposed

On acceptance this record supersedes CDR-0032, which stays accepted until then.

**Context.** The full suite went from 1137 to 941 CPU s with RV-402 and was back at about 1500 before
the wall limit of 420 s showed anything. Time varies by about 5% and CPU by about 10% between runs of
the same code. The number of processes a run starts repeats within 0.2%.

**Decision.**

1. *Unchanged from CDR-0032, for every project:* `[check.suite_limit]` is off by default and fails a
   run only when `CI` is unset, the test job had every CPU, and other processes used at most 10% of
   the CPU time, read from `/proc/stat`. Otherwise `check` prints why it did not fail.
2. *ravdo's own limits* go from 180 to 149 s (fast) and from 420 to 373 s (full): measured time plus
   15%, rounded down.
3. *Process budget.* A complete full run of ravdo's suite fails when it starts more processes than
   measured plus 3%: 90,099. The fast number is 42,130; a fast run over it passes, since every
   fast test runs again in `check --full` before main moves.
4. *Expensive tests.* A full run also fails when one test takes more than 9.5 s of wall time or of CPU
   time and is not on a list of ten known ones, which may only shrink.
5. Points 3 and 4 are judged under the rules of point 1. A coverage run is never judged. The process
   total is also not judged when other programs start more than 5 processes a second and, at that
   rate, started all of the excess. What is over a budget but not failed is written with the reason to
   `reports/check/test.log` only; `check` itself does not show it.
6. The CPU of the whole suite is printed and not limited.

The human decided on 2026-12-29 that a breached process budget fails `check --full` right away, and
the 15% and 3%. **Failing on an expensive test, not only naming it, is new here:** `check` hides the
log of a job that passes, so nobody would see the name.

**Open choice for the human: what the 15% is added to.** The limit is judged on the test job inside
`check --full`, which ran slower than the same suite started directly.

| 15% added to | Full: measured | Full limit | Fast: measured | Fast limit |
| --- | --- | --- | --- | --- |
| the direct run | 325.2 s | 373 s | 130.3 s | 149 s |
| the test job in `check` | 332, 343, 330 s; mean 335 | 385 s | pending | pending |

Recommendation: **the test job**, for both tiers, because that is what the limit judges. The direct
run leaves 8.7% above the slowest of the three test jobs, not 15%, while a judged run may lose up to
10% of the CPUs to other programs. The fast limit of 149 s is tighter still. In a sandboxed worker the
fast suite took 144.2 and 152.9 s with this change and 149.0 s with the old runner, and 145 s as the
test job of a check, so a worker's fast check could fail on it. The branch carries the lower pair
until the human chooses.

**Only ravdo's own test runner, not a feature.** The budget lives in `tests/suite_budget.json` and
`tests/suite_budget.py`; there is no new `ravdo.toml` key. The counter covers the whole machine and
exists only on Linux, and it says something only about a suite that, like this one, spends its time
starting processes. Few projects have such a suite. A public key would be hard to take back, and
per-test limits for users exist already (CDR-0030).

**Measurements.** Idle four-core machine, 4 jobs, by the coordinator. The baseline is from CIR-0264.

| | Baseline, 5bba20a | b90b7d9 | With RV-435, d6f533c | End state, with this change |
| --- | --- | --- | --- | --- |
| Fast: wall | 146.8, 148.6 s | 137.9 s | 130.3 s | pending |
| Fast: CPU | 499, 507 s | 467 s | 477 s | pending |
| Fast: processes | 40,884, 40,864 | 40,830 | 40,903 | pending |
| Full: wall | 425.1, 429.4 s | 325.3 s | 325.2 s | pending |
| Full: CPU | 1492, 1510 s | 1125 s | 1204 s | pending |
| Full: processes | 102,919, 102,940 | 87,630 | 87,475 | pending |
| Full: lines covered | 15,334 of 16,075 | not measured | 15,412 of 16,153 | pending |
| Full: branches covered | 5,063 of 5,496 | not measured | 5,073 of 5,508 | pending |
| Fast: coverage | not measured | not measured | not measured | pending |

The numbers in points 2 and 3 come from d6f533c. This change adds tests and processes, so they must be
set again from the end state before acceptance.

Distance to the goals, at d6f533c: fast 130.3 s against 60 s, full 325.2 s against 120 s, and 1204 CPU s
for the full suite (477 for the fast one) against 400. RV-432 and RV-437 are deferred; if one lands,
lower the numbers again.

The 9.5 s limit comes from 1,310 tests in the 57 modules long enough to hold an expensive one, in one
4-job run by the worker. Ten tests took 8.2 to 17.7 s and are listed. The next took 7.8 s, which
leaves it 22%. Pending: a full `--costs` run on the idle machine must confirm the limit and the list.

**Consequences.** A change that adds more than about 2,600 processes to the full suite must save them
elsewhere or lower other costs; raising a number needs a new decision. Passing runs pay nothing for the
count: it is read twice, and needs no root. Over the budget, the runner waits 4 s to measure other
programs. A burst of processes that ends before the suite does can fail an idle run. As in CDR-0032,
slow disk or network is not detected, and hosted CI and macOS judge nothing.

Alternatives not taken: failing the fast tier too (the human's decision names `check --full`); counting
only the suite's own processes (needs root, or a namespace that changes how the tests run); a limit on
the suite's CPU (varies too much); raising a limit, moving tests to the full tier, or cached or
selective results (ruled out by the human).

**Links.** RV-436, RV-338, RV-408, RV-417, RV-427, CDR-0030, CDR-0031, CDR-0032, CIR-0261, CIR-0264

**Acceptance.** Pending human review; record the date, evidence and linked task outcome here.
