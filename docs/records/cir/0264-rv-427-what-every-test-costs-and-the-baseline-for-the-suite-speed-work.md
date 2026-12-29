---
id: doc-cir-264
title: 'CIR-0264: RV-427: what every test costs, and the baseline for the suite speed work'
type: other
created_date: '2026-12-29'
---

# CIR-0264: RV-427: what every test costs, and the baseline for the suite speed work

Status: done 2026-12-29 · Tasks: RV-427 · Decisions: CDR-0030, CDR-0031, CDR-0032 · Commits: 5e22341, 21d04c4, 5bba20a

**Scope / outcome.** `.ravdo/ravdo test --costs` reports wall time, own CPU and child CPU for every test, the time outside tests for each module, and the processes the run started. A test fails when a module has no entry in `tests/durations.json`. The baseline below is what EN-024 to EN-033 are judged against.

**Machine and state.** Intel N100, 4 cores, `powersave` governor, Python 3.12.16, git 2.47.3, Linux 6.12. No other checks or workers were running; an idle agent, a terminal multiplexer and a board server were. They start processes too: 39 to 90 in 20 s with no test running. Revision 5bba20a, compared with e27458d for the runs without the report. The runs followed each other with a 20 s pause.

**Baseline.** 4 jobs, 125 modules, 2366 tests:

| Run | Command | Wall | CPU | Processes |
| --- | ------- | ---- | --- | --------- |
| fast 1 | `test --jobs 4 --costs` | 146.8 s | 499 s | 40,884 |
| fast 2 | `test --jobs 4 --costs` | 148.6 s | 507 s | 40,864 |
| full 1 | `test --full --jobs 4 --costs` | 425.1 s | 1492 s | 102,919 |
| full 2 | `test --full --jobs 4 --costs` | 429.4 s | 1510 s | 102,940 |

An earlier full run with `--times` instead of `--costs`, on 21d04c4, took 407.1 s and 1380 CPU s.

Coverage, from `test --full --jobs 4 --coverage reports/covenv` (coverage.py 7.18.0): 15,334 of 16,075 lines (95.39%) and 5,063 of 5,496 branches (92.12%).

**Verification.**

- Reconciliation: test and outside rows add up to the printed CPU total within its rounding in all four runs. Fixtures, imports and startup are 50 CPU s of the full suite.
- Repeatability: the full process totals differ by 0.02%, the fast ones by 0.05%.
- Report off: 494 and 504 CPU s, against 479 and 495 without the change, run alternately. The ranges overlap, and the process counts differ by at most 49 of about 40,900.
- One job, `test_run`, two runs: all 14 tests within 5%.
- One job, `test_worker_finish`, first two runs: 75 of 76 tests within 5%; one gave 76 and 68. In eight runs that test gave 68 seven times. Other tests had single high counts in other runs, which fits the background activity above.
- RED was captured for the report, the missing durations and the fixture skip below.

Not verified: a run on a system without `/proc/stat`; the missing counter was only simulated.

**Discoveries and limits.**

- The full suite takes 407 to 429 s here, on both sides of its 420 s limit, so `check --full` can fail on time alone until the suite gets cheaper.
- A small per-test process count needs more than two runs: a few background processes are more than 5% of it. Use the lowest count of several runs. Module and run totals are steady.
- The first version of the report crashed when `setUpClass` or `setUpModule` raised `SkipTest`, because no test had started. Review found it, and a test covers it now.

**Follow-ups.** None.
