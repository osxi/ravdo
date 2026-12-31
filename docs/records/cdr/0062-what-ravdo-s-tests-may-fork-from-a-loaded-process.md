---
id: decision-cdr-62
title: 'CDR-0062: What ravdo''s tests may fork from a loaded process'
date: '2026-12-31'
status: accepted
---

# CDR-0062: What ravdo's tests may fork from a loaded process

Status: accepted

**Context.** Most of the fast tier is many small Python starts. RV-432 asks for three separate verdicts
on forking from a server that is loaded before any test: bundled Python adapters, this repository's
`ravdo` commands, and the test modules. A candidate is a go when its modules use at least 25% less CPU
in the median of five one-job runs on an idle machine and a test answers every isolation question.

**Decision.** Forking repository commands is a go. Forking adapters and forking test modules are no-goes.

| Candidate | Modules | Forks | Before, CPU s, five runs | After, CPU s, five runs | Median saved | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| Adapters | 12 | 212 | 41.64, 45.76, 45.83, 45.84, 45.98 | 36.06, 36.17, 36.17, 36.20, 36.23 | 9.67 s, 21.1% | **no-go** |
| Commands | 9 | 173 | 56.82, 56.82, 56.91, 57.23, 57.39 | 34.22, 34.30, 34.31, 34.35, 34.37 | 22.59 s, 39.7% | **go** |
| Test modules | 117 | 117 | 239.55, 242.74, 242.85, 242.90, 243.32 | 223.56, 223.90, 224.14, 224.39, 224.85 | 18.70 s, 7.7% | **no-go** |
| *Small test modules, does not decide* | 25 | 25 | 4.47, 4.47, 4.48, 4.50, 4.52 | 1.51, 1.52, 1.52, 1.54, 1.55 | 2.96 s, 66.0% | none |

The coordinator measured on 2026-12-31 on an idle four-core machine, one job, before and after in turns, each
list sorted here. Every pair ran the same tests with the same skips and all passed. The tree is the one before
RV-437, which has since made the setup of two of the nine command modules cheaper (test_worker_land and
test_worker_two_repositories).

*What a go is worth.* The commands save 22.59 CPU s, 4.3% of the 522 that the fast tier uses (CDR-0061), or
about 6 s of its 144 s with four jobs if the saving spreads evenly. The 25% is of the nine modules, not of the
suite. The adapters would save 1.9% of the tier and the test modules 3.6%.

*Where it comes from.* Single starts, in short alternating blocks:

| Start | Real | Forked | Saved |
| --- | --- | --- | --- |
| Adapter, `capabilities` (flat-files, sqlite) | 44, 46 ms | 5, 6 ms | 39, 40 ms |
| Command, `version` | 77 ms | 10 ms | 67 ms |
| Command, `tasks --brief` | 284 ms | 193 ms | 91 ms |
| Command that loads every module (CDR-0053), `worker --help` | 251 ms | 54 ms | 197 ms |
| Test module, test_blocks | 161 ms | 23 ms | 138 ms |

**Modules, chosen before any time was measured** (committed first, from a count of process starts in the
fast tier, which is the tier the verdicts are about):

- *Adapters:* modules whose test process starts a bundled adapter at least five times outside a
  conformance suite. test_board_commands, test_cli_bridge, test_flat_files, test_preset_profile,
  test_records_store, test_renumber_tasks, test_shared_main_off, test_sqlite_board,
  test_telemetry_store, test_worker_claim_boards, test_worker_land_boards, test_workflow_root.
- *Commands:* modules whose test process starts this repository's `ravdo` at least five times.
  test_gitattributes, test_preset_setup, test_presets, test_setup, test_worker_land,
  test_worker_traces, test_worker_two_repositories, test_workflow_root, test_workflow_switch.
- *Test modules:* all 133 except the sixteen below. The 25 of them that `tests/durations.json` gives
  0.5 s or less are reported too, but do not decide.
- *Real as a whole, for all three:* test_check_runner, test_cpu_share, test_dispatch,
  test_framework_interrupted, test_framework_interrupted_commit, test_framework_switch,
  test_godot_shards, test_headless, test_install, test_install_stopped, test_preset_tools,
  test_upgrade_stopped (signals, sessions, time limits), test_startup, test_support,
  test_worker_imports (what a start loads), test_worker_sandbox (sandbox).

**Can a clean server keep what a real start keeps?** Yes for all six questions; all 21 tests pass.
Each test in the table compares a real start with a fork from the server. Those on patches, environment,
working directory and session also fork straight from the test process. That is the control for the patch
tests: it leaks the patch, so they can find a leak. Four more tests cover which starts stay real.

| Question | Test, and what it found |
| --- | --- |
| Patch | `test_a_patch_in_the_test_process_does_not_reach_the_adapter`: with `plugins.PROTOCOL` patched to 99, the probe saw 1 (real), 99 (direct fork), 1 (server). `test_a_patch_does_not_reach_a_bundled_adapter`: the same with flat-files itself. |
| Environment | `test_a_changed_environment_reaches_the_adapter_and_no_later_one`: an added and a removed variable reach the adapter, as in a real start, and are gone in the next. |
| Working directory | `test_a_changed_working_directory_reaches_the_adapter_and_no_later_one`: the same. |
| Session | `test_a_session_and_a_process_group`: a new session when asked for, else the caller's session and group. |
| Signals | `test_the_exit_code_after_a_signal`, `test_a_handler_of_the_test_process_is_not_inherited`, `test_ignored_and_blocked_signals_are_inherited`, `test_a_signal_sent_by_the_test`: equal to a real start. |
| Time limits | `test_a_time_limit_ends_the_adapter_and_its_children`: the unchanged `Adapter` times out after 1 s and kills the adapter and its child. |

`test_everything_the_probe_sees_is_as_after_a_real_start` compares 19 properties, among them umask,
open descriptors, `sys.path` and stream encodings. `test_what_one_module_leaves_behind_does_not_reach_the_next`
covers forked test modules.

**What a fork does not keep.** Two differences have a test; the rest follow from the design.

- *A forgotten import is hidden.* Code that uses a module it never imports fails after a real start and
  passes in a process that has loaded everything. This matters since commands load modules on demand
  (CDR-0053).
- All forks of a run share one hash seed, so an order that depends on it varies less.
- The parent process is the server, and the modules the server loaded are not torn down at exit.

**What stays real.** The prototype decides per start, and falls back to a real one for:

- conformance suites. In the full tier they make 583 of the 922 adapter starts in the 23 modules counted,
  and they start all fourteen bundled adapters, so ADR-0007's real path is kept there. The herdr launcher
  runs through a wrapper process;
- installed copies, pinned frameworks and fixtures: only a file in this repository's `framework/` is
  forked;
- another interpreter on `PATH`, or a changed `PYTHON*`, `LC_*` or `LANG*` variable;
- coverage runs, and the sixteen modules above.

**Consequences.** A go is a separate task that the human approves. It would have to deal with:

- the sandbox of a worker refuses named Unix sockets, so the server must use an inherited socket pair;
- the prototype replaces three private methods of `subprocess.Popen` and reads `/proc`. It ran on Linux with
  Python 3.12 only; hosted CI also runs 3.11, 3.14 and macOS, which would need a real start or more work;
- process budgets (CDR-0061) do not change: a fork counts as a process.

**Alternatives.** Fork from the test process: a patch leaks. Call adapters in process: a patch, the
environment and the working directory are then shared with the test. Leave the starts as they are: the result of a no-go.

**Evidence.** The prototype, the 21 tests, the measuring script and its results are kept in the coordinator's
`reports/`, which git ignores; nothing of them is merged.
**Links.** RV-432, ADR-0007, CDR-0053, CDR-0061. CDR-0044 is the model for a spike whose prototype is not
kept.
**Acceptance.** Accepted as written by the human on 2026-12-31 (interactive decision, RV-432), with the
measurements above as evidence. The go for commands is not taken up: RV-438 is closed as won't do, since 4.3% of
the fast tier does not pay for test code that replaces private methods of `subprocess.Popen` and for forgotten
imports that a fork hides. So nothing is forked in the tests.
