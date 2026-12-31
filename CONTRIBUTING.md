# Contributing

ravdo is built with ravdo. This repository runs in *self mode*: `.ravdo` is a symlink to
`framework/`, the board is in `backlog/`, and decisions are in `docs/records/`. When you contribute
you use the same process as ravdo's users.

## Report a bug or suggest something

Open a [GitHub issue](https://github.com/osxi/ravdo/issues). For a bug, include the output of
`.ravdo/ravdo version` and `.ravdo/ravdo doctor`, what you ran and what happened. Remove anything
private first. Report a vulnerability privately, as [SECURITY.md](SECURITY.md) describes.

## Fork and open a pull request

1. Fork the repository on GitHub and clone your fork.
2. Create a branch for your change.
3. Make the change and run the checks ([Change something](#change-something)).
4. Push the branch to your fork and open a pull request against `main`. Say what you changed, which
   task it covers if there is one, and what you could not verify.

You do not need Herdr or asdf to contribute. Herdr only runs parallel workers, and asdf is one way
to install the right tool versions.

## Set up

You need git, a shell, Python 3.11+, [uv](https://docs.astral.sh/uv/) and Node.js (for the board,
which runs through `npx`). `.tool-versions` pins the Python and Node.js versions the maintainer
uses. A new machine's system `python3` is often too old (ravdo says so instead of crashing). Install
uv with [Astral's standalone installer](https://docs.astral.sh/uv/getting-started/installation/),
which puts `uv` and `uvx` in `~/.local/bin`; that folder must be on `PATH`. Then run:

```sh
.ravdo/ravdo doctor
```

Format and lint set `UV_CACHE_DIR` and `UV_TOOL_DIR` inside `.uv-cache`: each worktree has its own
ignored cache, writable by sandboxed workers. The first run in each worktree needs network access to
fetch ruff through `uvx`; `worker launch` runs `setup` for that before a worker goes offline.
Without asdf, skip `ravdo setup`: it starts with `asdf install`.

If you use [asdf](https://asdf-vm.com), it can install the pinned versions:

```sh
asdf plugin add python
asdf plugin add nodejs
asdf install
.ravdo/ravdo setup
```

`asdf install` comes first because `.ravdo/ravdo` itself needs the pinned Python. `ravdo setup`
runs `[commands].setup` from `ravdo.toml`: it repeats `asdf install` (harmless) and fetches the
pinned ruff.

Ruff and uv are development tools of this repository only. ravdo uses only the standard library at
runtime, and consuming projects never need uv. Credits are in `CREDITS.md`.

## Find work

```sh
.ravdo/ravdo ready
.ravdo/ravdo backlog task RV-N --plain
```

The task is the contract: objective, scope, acceptance criteria. Stay inside it. The maintainer
looks after the board, so name anything else you found in your pull request instead of adding a
task. Tasks labeled `lane-human` and `needs-decision` wait for the maintainer. Read `AGENTS.md` and
any decision record the task names (`docs/records/README.md`). Do not contradict an accepted ADR or
CDR; propose a superseding one.

## Change something

1. Write the failing test first and run it, then make it pass. Tests are `unittest` under `tests/`.
2. Keep changes small. Hotspot files have line budgets in `ravdo.toml [hotspots]`.
3. Finish with:

   ```sh
   .ravdo/ravdo format
   .ravdo/ravdo check --jobs 4
   ```

   Read the last line; it must be `All checks passed.` The coordinator runs `check --full` on the
   merged result before main moves to it.
4. Use synthetic data only: no secrets, emails, personal names or home paths. `.ravdo/ravdo scan`
   runs inside `check`.
5. Third-party code or dependencies need a license on the allowlist in `ravdo.toml [licensing]`.

Commit on your branch with a clear message. Do not push to the main branch directly.

## Run waves on this repo

This section is for the maintainer; a pull request needs none of it.

The maintainer's session acts as coordinator and follows `.ravdo/docs/process/wave.md`:

1. Pick disjoint ready tasks and get approval.
2. Run `.ravdo/ravdo worker launch ...` for each one; it also claims the task. Each worker gets its
   own git worktree and branch, commits there and writes a handoff in the ignored `reports/`
   directory.
3. Review with `.ravdo/ravdo handoff` and run `.ravdo/ravdo worker finish` for one slice at a time: it
   checks the merge with `check --full` before main moves.
4. Write the task's Final Summary, and a CIR only when `.ravdo/docs/process/records.md` calls for
   one.

Delegation rules are in `.ravdo/docs/process/delegation.md`.

## Decisions and records

Consequential choices become ADRs or CDRs (`.ravdo/ravdo records new adr "Title"`). They stay
*proposed* until the maintainer accepts. After changing a record's status run
`.ravdo/ravdo records sync` so the index in `docs/records/README.md` matches.

## Documentation

The README stays short; detail goes in `docs/guide.md`. Both are tested: `tests/test_readme.py` runs
every `.ravdo/ravdo` command in them past the dispatch table, and checks their relative links and
the README's sections and length. When you add or rename a command, update both.

## Checks and CI

**Lint and format.** `format` uses Ruff's formatter; `lint` and `check` run Ruff's E/F/W/I/B/UP
rules. To apply safe fixes, run `.ravdo/ravdo lint --fix`, then format again. Both run
`uvx ruff@<version>`. To move that pin, change it in `setup`, `format`, `format_check` and `lint`
together in `ravdo.toml [commands]`; a test holds them equal. Consuming projects choose their own
lint and format commands. A missing development tool does not make `doctor` fail.

**Tests.** The configured test command is `python3 tests/run.py`. It runs the test modules in
parallel and skips the slow ones, such as the install and upgrade e2e tests. `check --full` runs
`python3 tests/run.py --full`, which includes them. `check` also runs the privacy scan and the leak
gate. The modules that took longest start first; when the suite changed, run
`.ravdo/ravdo test --full --times` on a quiet machine and commit `tests/durations.json`.

Do not build the same git repositories for every test. Write a `build(path, ...)` function and call
`support.copy_repositories(at, build, ...)`: it runs `build` once per module and set of arguments,
copies the result and points remotes, worktrees and settings into the copy, without starting git.
Add the function to `COPIED` in `tests/test_copied_repositories.py`, which checks that.

**Test costs.** `.ravdo/ravdo test --jobs 4 --costs` opts into JSON lines, slowest CPU first,
before the usual summary. Add `--full` for slow tests or module names to narrow the run.
Each test row uses `test` and `secs` from the `RAVDO_TEST_TIMES` format, plus `cpu`, `own_cpu`
and `children_cpu` in seconds. Skipped tests have `secs: null`; subtests belong to their parent
test. Timing includes setup, teardown and cleanup for each test. Module rows have `module`,
`phase: "outside tests"`, `secs` and `cpu`: imports, module/class fixtures, interpreter startup
and other time outside test intervals. The final `scope: "run"` row gives total module CPU and
the whole machine's process count. Summing test and outside CPU rows reconciles with that total.
The report does not write `RAVDO_TEST_TIMES` or change `durations.json`; add `--times` to refresh
module durations separately. Every run measures its tests in this way; without `--costs` the rows
are not printed.

With `--jobs 1`, test rows also give `processes`, and module rows give `module_processes`
(including startup, fixtures and tests). These are differences of `/proc/stat`'s `processes`
counter. With overlapping modules these fields are omitted. Counts read as `"not available"`
when the counter cannot be read. Measure on an idle machine: counts include unrelated activity,
and CPU seconds depend on CPU frequency and contention. Record jobs, Python version, machine
state and commands alongside repeated measurements; keep coverage runs separate from timing.

**Suite budget.** `tests/suite_budget.json` caps what the suite may cost, beside the time limits in
`ravdo.toml [check.suite_limit]`. When all tests pass, the runner compares:

- `processes`: the processes a run of all modules started, for each tier. Every such run prints the
  total. It repeats within 0.2%, so it shows growth that the time limits cannot.
- `test_secs`: the wall time and the CPU time of one test. Tests in `expensive_tests` may take
  longer. That list may only shrink: make a new test cheaper instead of adding it. A listed test that
  needs less than half the limit in a judged run of all modules is named, so that you can take it off.

A `--full` run over either number fails, so `check --full` fails too. Like the time limits, it is
judged only when `CI` is unset, the run had every CPU and other programs used at most 10% of the CPU
time; a coverage run is never judged. Over the process budget, the runner also measures for 4 seconds
how many processes other programs start. It does not fail the run when that is more than 5 a second
and would explain all of the excess. A fast run, or one that is not judged, prints the same lines
with the reason and passes. Inside `check` you then see them only in `reports/check/test.log`. When
the suite gets cheaper, lower the numbers: the measured total plus 3%, and the measured time plus 15%.

**Coverage.** Lines and branches, with child processes and installed copies of the framework, into
`reports/coverage/`. coverage.py is a tool for this measurement only, in an environment of its own:

```sh
python3 -m venv reports/covenv && reports/covenv/bin/pip install coverage==7.18.0
.ravdo/ravdo test --full --coverage reports/covenv
```

It takes about three times as long as the suite. Before you remove or merge tests, keep the
`coverage.json` of the old state; with `--coverage-base <file>` the run fails and names each module
whose share of covered lines or branches is lower.

**CI.** GitHub Actions runs the full check on GitHub-hosted runners: Linux with Python 3.11 (the
floor) and 3.14 (the newest), and macOS with 3.14. Every pull request runs it, docs-only ones too; a
push that changes only `backlog/` or `docs/` does not. The `check` job succeeds only when all of
them pass, so it is the one status branch protection requires. Actions are pinned by commit SHA with
the release in a comment, and Dependabot proposes updates.

**Changelog.** Add your entry under `## Unreleased` in `framework/CHANGELOG.md`; add that heading
above the newest release if it is missing. The file merges with `merge=union`, so parallel entries
do not conflict, but a bad merge can leave a duplicate heading or put an entry in a released
section. The `changelog` job in `[check.extra]` catches both, and fails if the file is missing. It
replaces the built-in step, which `changelog_guard = false` turns off here. It compares released
sections with their git tags, so without the tag, check by hand that each entry is in the right
section. The rules, and how to correct a released section on purpose, are in
[checks.md](framework/docs/process/checks.md#changelog-headings-and-released-sections).

### Releasing

A release is the maintainer's decision. With no worker running and no branch waiting to merge:

1. Rename `## Unreleased` in `framework/CHANGELOG.md` to `## X.Y.Z`, and set the same version in
   `framework/VERSION`, `framework/data/config_shape.json`, and the clone commands and examples in
   `README.md` and `docs/guide.md`. With 0.7.0, remove the note about v0.6.0 below the clone command
   in both; a test fails while it is there.
   Refresh the managed blocks with `.ravdo/ravdo init --self`.
2. Run `check --full`, commit, push and wait for hosted CI.
3. Test a clone of that commit: a new install with `--framework committed` (without the tag there
   is nothing to pin yet), and an upgrade from the previous release.
4. Tag that commit `vX.Y.Z` and push the tag **before any further merge**. The changelog guard
   compares released sections with their tag, so an entry merged earlier would go unnoticed.
5. From the public tag, test a default install, a second clone of that project and an upgrade of a
   pinned one, each with an empty `RAVDO_CACHE`.
6. Create the GitHub release from the tag, then add a new `## Unreleased` heading with the next
   entry.

### Leak gate

For the leak gate, put one Python regular expression per line in `leak-patterns.local.txt`.
Blank lines are ignored; use inline flags such as `(?i)` for case-insensitive matches.
The existing `*.local.*` ignore rule keeps this file local. Never commit it or its identifying
words. The gate scans tracked working files, staged content, paths, messages and historical content
across all refs, and withholds matching text from diagnostics. Missing patterns produce an explicit
skip (including in CI); invalid, empty or tracked patterns files fail the gate.

## Known limitations

Test cost process counts are machine-wide and meaningful only on an idle machine. CPU includes
children reaped during each interval; a child outliving its test is charged when it is reaped.
Abrupt interpreter exits can lose that module's per-test rows; its module total is still reported.

Suite budget: a burst of processes from another program that ends before the suite does counts as the
suite's own, so an otherwise idle full run can fail; run it again. The number of listed expensive tests
is checked, not which tests they are, and a listed test may get slower without a message of its own.
