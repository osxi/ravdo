# Parity checklist

Reading tier: coordinator. Result of the read-only audit of the workflow ravdo was extracted from
(RV-50). Rows are grouped by area and described generically. Every row maps to `done: <where>`, a
board task (`RV-N`), or `dropped: <reason>`. `tests/test_parity_checklist.py` rejects an unmapped
row and a task id that is not on the board. Re-run the audit when the process changes.

Dropped rows are never silently lost: stack-specific behavior belongs to a stack preset (RV-16,
RV-17) and project-specific rules belong to the consuming project's own section of `AGENTS.md`.

## Agent entry rules

| ID | Source item | Mapping |
|---|---|---|
| E-01 | Entry file stays short and links deeper | done: managed block in `AGENTS.md`; entry word budget in `docs_budget` |
| E-02 | Run the doctor, then pick work from the ready list | done: `ravdo doctor`, `ravdo ready` |
| E-03 | The task is the contract; stay inside it; write follow-ups | done: managed block and worker contract |
| E-04 | Read the decision records the task cites; never silently contradict an accepted one | done: managed block, `docs/process/records.md` |
| E-05 | Human-lane tasks are never claimed by an agent | done: managed block, `lane-human` skipped by wave playbook |
| E-06 | Test first, show the failing run, say so when it was not captured | done: managed block, handoff template |
| E-07 | Fast tier test time limit per test | done: per-test time budgets with full-only exceptions (RV-81) |
| E-08 | Layering, determinism, public-API and data-driven-content rules of the product code | dropped: product rules; a consuming project writes them under its own heading in `AGENTS.md` |
| E-09 | Single source for colors and for the product display name | dropped: product rules for the consuming project |
| E-10 | Language and import conventions of one engine | dropped: stack-specific; RV-17 for the engine preset |
| E-11 | Hotspot files stay thin within line budgets | done: `[hotspots]` and `ravdo hotspots` |
| E-12 | Lint configuration lives in tool config files, one per language | done: `ravdo.toml [commands]`, project `ruff.toml` |
| E-13 | Do not edit the engine project file unless the task says so | dropped: stack-specific; hotspot list in a preset (RV-17) |
| E-14 | Look at visual work through a screenshot command | done: `ravdo shot` from `[commands]` |
| E-15 | State what a human must still judge | done: handoff Not verified, review-debt label |
| E-16 | American English everywhere, lint-enforced | done: `ravdo spelling`, `spelling = "en-US"` |
| E-17 | Pre-release windowed smoke loop outside check | done: `ravdo smoke`, integration.md Smoke run |
| E-18 | Format, then the fast check, until it prints All checks passed | done: managed block, `ravdo format`, `ravdo check` |
| E-19 | Full check by the coordinator before every merge | done: `ravdo check --full`, integration.md |
| E-20 | Small commits; workers never push, add remotes or publish | done: managed block, worker deny rules |
| E-21 | Coordinator pushes the main branch after a green full check, never forces | done: `policy.push_after_integrate`, delegation.md Pushing |
| E-22 | Write a CIR when a slice needs one; workers draft it in the handoff | done: managed block, handoff template |
| E-23 | Say whether a user can reach the work from a fresh start | done: handoff section, integration.md step 7 |
| E-24 | Update the task: check off criteria, add notes | done: managed block |
| E-25 | Synthetic data only; never commit saves, screenshots or diagnostics | done: managed block, `reports/` and `telemetry/` ignored |
| E-26 | Privacy scan runs inside check | done: `ravdo scan` |
| E-27 | Generated assets only; third-party assets registered with provenance | RV-55: registration helper; the policy itself is in licensing.md (RV-38) |
| E-28 | Proprietary license; third-party license allowlist; credits file | done: `docs/process/licensing.md`, `[licensing]`; install questions RV-54 |
| E-29 | Unsure about a license: stop and flag a decision | done: managed block, `needs-decision` |

## Board rules

| ID | Source item | Mapping |
|---|---|---|
| B-01 | Board CLI pinned and wrapped | done: `ravdo backlog` (pinned) |
| B-02 | Claim a task by status and assignee | done: managed block |
| B-03 | Roadmap id in every title, categories from config | done: `[board.roadmap_categories]` |
| B-04 | Label set: priority, size, lane, decision, debt | done: managed block, `ready` output |
| B-05 | Follow-ups carry criteria and a milestone; ready fails otherwise | done: `ravdo ready` board problems |
| B-06 | Duplicate roadmap id fails, archived tasks included | done: `board.problems` |
| B-07 | Task create refuses a reserved roadmap id and is serialized by a lock | done: `backlog_create.py`; RV-77 stale lock recovery |
| B-08 | Ready list sorted by priority then id; dependencies must be Done | done: `board.ready` |
| B-09 | Ready lists in-progress tasks and tasks waiting on a decision | done: `ravdo ready` |
| B-10 | Ready lists the debt count and whether a gate is due | done: `ravdo ready`, gates.md |
| B-11 | Ready filter by lane | done: `ravdo ready --lane` |
| B-12 | Ids are never hand edited | done: managed block |
| B-13 | Board reading works without the board CLI installed | done: board adapters read task files directly (ADR-0006) |
| B-14 | Brief list and task views | done: `--brief`, `ravdo handoff` |

## Records

| ID | Source item | Mapping |
|---|---|---|
| R-01 | Three record kinds with numbered files and an index | done: `docs/records/`, `ravdo records sync` |
| R-02 | Create a record from a template | done: `ravdo records new` |
| R-03 | Check frontmatter, id, title, number uniqueness | done: `ravdo records check` |
| R-04 | Body status agrees with frontmatter; superseded target must exist | done: `records.py` |
| R-05 | Links into the board and the generated index stay in sync | done: `ravdo records sync` and check |
| R-06 | Accepted records are superseded, never rewritten | done: `docs/process/records.md` |
| R-07 | Workers draft records in the handoff; the coordinator numbers them | done: handoff template, integration.md |
| R-08 | Candidate decisions reviewed and accepted by the human | done: `docs/process/decisions.md` |
| R-09 | Spike task template | done: `ravdo records template spike`, RV-37 |
| R-10 | Research notes convention | done: kickoff.md, RV-39 |
| R-11 | Records store is a replaceable part | done: RV-60 |

## Commands and flags

| ID | Source item | Mapping |
|---|---|---|
| C-01 | `doctor` inspects prerequisites | done: `ravdo doctor` |
| C-02 | `run`, `editor`, `import` for the engine | dropped: stack-specific; `[commands] run` exists, engine import in RV-17 |
| C-03 | `test` with path, timeout, full tier and job cap | done: `ravdo test [--full] [--jobs]`; path and timeout belong to the configured command |
| C-04 | `check` with full tier, job cap and per-step timeout | done: `ravdo check [--full] [--timeout] [--jobs]` |
| C-05 | `check` skips time limits on slow hosted machines | done: `check --no-time-budgets` (RV-81) |
| C-06 | Quick steps stop at the first failure; jobs then run in parallel | done: `check.py` |
| C-07 | One line per job, full log only for failures, logs kept | done: `reports/check/` |
| C-08 | `FAILED: <step>` line for every failure | done: `check.py` |
| C-09 | `smoke` bounded, windowed, outside check | done: `ravdo smoke` |
| C-10 | `shot` with scene, size, seed, output, frame count, save and an all-scenes sweep | done: `ravdo shot` passes arguments to the configured command; scenes belong to the project; engine presets RV-17 |
| C-11 | `export` of release builds | done: release adapter profile (RV-68); the engine preset (RV-17) has no export |
| C-12 | `gen` regenerates procedural assets | dropped: product asset pipeline |
| C-13 | `ready [--lane]` | done: `ravdo ready` |
| C-14 | `scan` | done: `ravdo scan` |
| C-15 | `lint` aggregates linters, format check and hotspot budgets | done: `ravdo lint`, `ravdo hotspots` |
| C-16 | `format` | done: `ravdo format` |
| C-17 | `assets` verifies third-party provenance | RV-55: licensing helper; RV-56: presets report dependency findings |
| C-18 | Performance benchmark, input-feel table and replay commands of the product | dropped: product tooling; any project can add `[commands]` entries or plugins |
| C-19 | `pytest` runs the tool tests | done: `[commands] test`, check job `test` |
| C-20 | `records sync\|check\|new` | done: `ravdo records` |
| C-21 | `telemetry harvest\|outcome\|report\|prices` | done: `ravdo telemetry`; gaps in telemetry rows below |
| C-22 | `backlog` passes through to the pinned board CLI | done: `ravdo backlog` |
| C-23 | Tool version pin file and doctor check | done: `ravdo doctor`; engine pin in RV-17 |
| C-24 | One entry point for every command | done: `.ravdo/ravdo`, dispatch overrides |
| C-25 | State digest for resuming after a context clear | done: `ravdo resume` (added beyond the source) |

## Telemetry

| ID | Source item | Mapping |
|---|---|---|
| T-01 | Read-only harvest of Claude and Codex session logs | done: `telemetry harvest` |
| T-02 | Never store prompts, tool output, paths or account ids | done: telemetry package, RV-12 |
| T-03 | Append-only store, last line per id wins, gitignored | done: `telemetry/` |
| T-04 | Task ids read from the branch name | done: `task_from_branch` |
| T-05 | Manual signals: check_full, corrections, accepted, escalated_to, regression | done: `telemetry outcome` |
| T-06 | Manual signals: handoff_complete, merged, human_intervention | done: `telemetry outcome` (RV-82) |
| T-07 | Outcome flags for attempt, note and failed jobs | done: `--attempt`, `--note`, `--jobs` (RV-82) |
| T-08 | Outcomes derived from git: merge, post-merge fixes, subsystems, hotspots | done: `telemetry harvest` (RV-82) |
| T-09 | Timed check and test runs recorded per checkout | done: `record_timing` |
| T-10 | Timings from worktrees imported at harvest | done: RV-84 |
| T-11 | Store directory override by environment variable | done: RV-84 |
| T-12 | Wall time split excludes idle time | done: RV-30 |
| T-13 | Report grouped by provider, model, effort, category, size, period | done: `telemetry report --by` |
| T-14 | Report date window, role filter, plan quota and stage cells | done: `telemetry report --since`, `--role`, quota section (RV-83); stage cells left out |
| T-15 | API-equivalent cost from a prices file; dated rates kept | done: RV-13; cost per attempt group incl. advisor (RV-110); RV-74 per slice |
| T-16 | Long-context price tier | dropped: left out of RV-83 (CIR-0258) |
| T-17 | Refresh prices as a reviewed diff, applied only by a human | done: `telemetry prices [--apply]`; RV-76 survives upgrade |
| T-18 | Session model ids mapped to price keys | done: RV-75 |
| T-19 | Context size and cache measures per attempt | done: RV-44 |
| T-20 | Telemetry informs choices and never routes work | done: telemetry docs; RV-15 keeps a human approval |
| T-21 | Telemetry store is a replaceable part | done: RV-61 |

## Worker launch and watch

| ID | Source item | Mapping |
|---|---|---|
| W-01 | Launch from a task number, slug, provider, model, effort, refs and notes | done: `ravdo worker launch` |
| W-02 | Branch `feat/<prefix>-N-slug` and workspace label per task | done: `worker.py` |
| W-03 | Worker permission file installed from a template | done: `framework/worker/` |
| W-04 | Allow list: project command, git add, commit, status, diff, log, show, read tools | done: `claude-settings.json` |
| W-05 | Deny list: push, remote, fetch, pull, clone, config, gh | done: `claude-settings.json`, `codex-worker.rules` |
| W-06 | Codex rule file: forbid only, allow nothing (the coordinator commits; RV-340) | done: `codex-worker.rules` |
| W-07 | Codex start flags: model, effort, sandbox, approvals | done: `worker.py` |
| W-08 | Codex gets the entry essentials because it reads no Claude file | done: `CODEX_EXTRAS` |
| W-09 | Workspace and agent name overrides | done: `HERDR_WS`, `AGENT_NAME` |
| W-10 | First-launch trust prompt handled | done: `TRUST_WAIT_MS`, delegation.md |
| W-11 | Rejected model detected after start | done: RV-53 |
| W-12 | Handoff path in ignored `reports/`; contract text from one template | done: `worker-contract.md` |
| W-13 | Contract standing rules: scope, TDD, no push, command only, no pattern kills, full suites near changes, reachability, format and fast check, budget-only failures hand off | done: `worker-contract.md` template |
| W-14 | Correction round text with Review fixes | done: worker-contract.md |
| W-15 | Watch event: BLOCKED on approval | done: `worker watch` |
| W-16 | Watch event: READY needs five conditions | done: `worker watch` |
| W-17 | Watch event: finished handoff over a dirty worktree | done: `worker watch` |
| W-18 | Watch event: about ten minutes idle without a handoff | done: `IDLE_POLLS` |
| W-19 | Watch event: agent gone | done: `worker watch` |
| W-20 | Untracked sandbox placeholder is not dirt | done: `worker.py` |
| W-21 | Task title read for the contract | done: RV-57 |
| W-22 | Close-out: exit worker, harvest, remove worktree and workspace | done: `worker finish` (RV-33), `worker close` (RV-71) |
| W-23 | Launcher and monitor are replaceable parts | done: RV-64, RV-65 |
| W-24 | Codex git metadata read-only in the sandbox | done: RV-69 |
| W-25 | Codex start rate cap | done: RV-70 |

## Process docs

| ID | Source item | Mapping |
|---|---|---|
| D-01 | Charter: priorities and working agreements | done: `docs/process/charter.md` |
| D-02 | Worker contract and correction round | done: `worker-contract.md` |
| D-03 | Delegation: when to delegate, parallel limits, hotspots | done: delegation.md, `policy.max_workers` |
| D-04 | Model and effort tiers, cheapest that does the job | done: delegation.md, `[models]` |
| D-05 | Ask the human first for expensive picks | done: `models.ask_first` |
| D-06 | Approval table before each batch | done: delegation.md Approval table |
| D-07 | Herdr workflow and monitor | done: delegation.md |
| D-08 | Work without Herdr | done: delegation.md |
| D-09 | Optional second provider rules, mapping, limits, capacity and usage-limit handling | done: delegation.md Codex workers |
| D-10 | Integration order: merge, conflict check, format, full check, outcomes, reachability, Done, record | done: integration.md |
| D-11 | Exit the worker, harvest, remove worktree | done: RV-71 |
| D-12 | Push after a green full check | done: delegation.md Pushing |
| D-13 | Read the hosted CI run after each push | done: RV-80 |
| D-14 | Human gates: conditions, tasks, resuming, waivers | done: gates.md |
| D-15 | Gate checklist items give the exact path from a fresh start | done: gates.md |
| D-16 | Keeping coordinator context small | done: delegation.md Context, lessons.md |
| D-17 | Identity and renaming of the product | dropped: product document |
| D-18 | Product architecture, art, extension, localization and domain reference notes | dropped: product documents; research convention kept in kickoff.md |
| D-19 | Input-feel and benchmark tool docs | dropped: product tooling documents |
| D-20 | Licensing policy: allowlist, registration, what must accompany a build | done: licensing.md, RV-38 |
| D-21 | Records process doc | done: records.md |
| D-22 | Kickoff, wave and plugin docs | done: added beyond the source (kickoff.md, wave.md, plugins.md) |
| D-23 | Entry docs and handoffs have size budgets | done: `ravdo docs-budget` |

## Lessons

| ID | Source item | Mapping |
|---|---|---|
| L-01 | Workers need an allowlist file or block on prompts | done: delegation.md, worker files |
| L-02 | Trust prompt on first launch | done: delegation.md |
| L-03 | Handoff lives in ignored `reports/` | done: worker-contract.md |
| L-04 | Engine tool rewrites import files outside the wrapper | dropped: stack-specific (RV-17) |
| L-05 | Second provider smoke test findings | done: delegation.md Codex workers |
| L-06 | Early monitor fire while the worker's own check runs | done: READY needs HANDOFF COMPLETE last |
| L-07 | Never chain a filtered check with a commit | done: lessons.md |
| L-08 | A lone time-budget failure may pass on rerun | done: lessons.md |
| L-09 | Run the full tier of suites near a change | done: lessons.md |
| L-10 | Hand off after two budget-only failures | done: lessons.md |
| L-11 | Check for conflict markers after every merge | done: lessons.md |
| L-12 | Exact fresh-start path per gate item | done: gates.md |
| L-13 | Launch with an explicit workspace after a close | done: `HERDR_WS` |
| L-14 | Two parts of one task need distinct agent names; allowlist file conflicts | done: `AGENT_NAME`; RV-80 for the merge lesson |
| L-15 | Environment-variable prefix misses allowlist rules | done: lessons.md |
| L-16 | Shared cache poisoned by a test that mutates a resource | dropped: stack-specific (RV-17) |
| L-17 | Force-added handoff makes the watcher see a dirty file | done: integration.md step 1 |
| L-18 | Hosted CI failed unread for several pushes | done: RV-80 |
| L-19 | Never kill processes by pattern | done: lessons.md |
| L-20 | Keep full-check merges off the busiest machine stretch | done: RV-80 |

## Checks, privacy and CI

| ID | Source item | Mapping |
|---|---|---|
| K-01 | Privacy patterns: keys, tokens, emails, phones, ids, home paths | done: `privacy_scan.py` |
| K-02 | Placeholder allowances and a per-line opt-out | done: `privacy_scan.py` |
| K-03 | Binary and generated suffixes skipped | done: `privacy_scan.py` |
| K-04 | Spelling lint with a word list | done: `ravdo spelling` |
| K-05 | Hotspot line budgets | done: `ravdo hotspots` |
| K-06 | Records check inside check | done: `quick_steps` |
| K-07 | Provenance check inside check | RV-55 |
| K-08 | Shard planning from recorded timings | dropped: stack-specific; RV-17 for engine sharding, RV-81 for time limits |
| K-09 | Ignored local-file pattern for permission files | done: `*.local.*` in the ignore block |
| K-10 | Hosted workflow runs check and export on push to main, skipped for backlog and docs paths | done: `check --full` on push, skipped for `backlog/` and `docs/` (RV-22, RV-80); no export step |
| K-11 | Leak check against source-project words | done: RV-22 |
| K-12 | Tool versions and dev requirements pinned | done: `.tool-versions`, `uvx ruff@<version>` in `ravdo.toml [commands]`, backlog pin |

## Replaceable parts (added beyond the source)

| ID | Source item | Mapping |
|---|---|---|
| S-01 | Board backend, other adapters and conformance | done: ADR-0006, ADR-0007; RV-59 to RV-68 |
