# Contributing

ravdo develops itself. This repository is a ravdo project in *self mode*: `.ravdo` is a symlink to
`framework/`, the board is in `backlog/`, and ravdo's own decisions are in `docs/records/`. You
contribute the way ravdo users work, so you also test the process.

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
uses. A new machine's system `python3` is often too old (ravdo says so instead of crashing).
Install uv with
[Astral's standalone installer](https://docs.astral.sh/uv/getting-started/installation/), which puts
`uv` and `uvx` in `~/.local/bin`; that folder must be on `PATH`. Then run:

```sh
.ravdo/ravdo doctor
```

Format and lint set `UV_CACHE_DIR=.uv-cache`: each worktree has its own ignored cache, writable by
sandboxed workers. The first run in each worktree needs network access to fetch ruff through `uvx`.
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
task. Tasks labeled `lane-human` and `needs-decision` wait for the maintainer. Read `AGENTS.md` and any decision record the task names (`docs/records/README.md`).
Do not contradict an accepted ADR or CDR; propose a superseding one.

## Change something

1. Write the failing test first and run it, then make it pass. Tests are `unittest` under `tests/`.
2. Keep changes small. Hotspot files have line budgets in `ravdo.toml [hotspots]`.
3. Finish with:

   ```sh
   .ravdo/ravdo format
   .ravdo/ravdo check --jobs 4
   ```

   Read the last line; it must be `All checks passed.` The coordinator runs `check --full`
   before every merge.
4. Use synthetic data only: no secrets, emails, personal names or home paths. `.ravdo/ravdo scan`
   runs inside `check`.
5. Third-party code or dependencies need a license on the allowlist in `ravdo.toml [licensing]`.

Commit on your branch with a clear message. Do not push to the main branch directly.

## Run waves on this repo

This section is for the maintainer; a pull request needs none of it. The maintainer's session acts as coordinator and follows `.ravdo/docs/process/wave.md`: pick
disjoint ready tasks, get approval, claim each (`.ravdo/ravdo backlog task edit RV-N -s "In
Progress" -a @name`), then `.ravdo/ravdo worker launch ...`. Each worker gets its own Herdr
worktree and branch, writes a handoff in the ignored `reports/` directory, and commits. The
coordinator reviews with `.ravdo/ravdo handoff`, runs `check --full`, merges one slice at a time
and writes a CIR with `.ravdo/ravdo records new cir "Title"`. Delegation rules are in
`.ravdo/docs/process/delegation.md`.

## Decisions and records

Consequential choices become ADRs or CDRs (`.ravdo/ravdo records new adr "Title"`). They stay
*proposed* until the maintainer accepts. After changing a record's status run
`.ravdo/ravdo records sync` so the index in `docs/records/README.md` matches.

## Documentation

The README stays short; detail goes in `docs/guide.md`. Both are tested: `tests/test_readme.py` runs
every `.ravdo/ravdo` command in them past the dispatch table, and checks their relative links and
the README's sections and length. When you add or rename a command, update both.

## Checks and CI

`format` uses Ruff's formatter; `lint` and the check gate run Ruff's E/F/W/I/B/UP rules.
To apply safe lint fixes, run `.ravdo/ravdo lint --fix`, then format again.
Both run `uvx ruff@<version>`, pinned in `ravdo.toml [commands]`; to move the pin, change it in
`setup`, `format`, `format_check` and `lint` together (a test holds them equal). Consuming projects choose their own
lint and format commands. A missing development tool does not make `doctor` fail.

GitHub Actions runs the full check on GitHub-hosted runners: Linux with Python 3.11 (the floor)
and 3.14 (the newest), and macOS with 3.14. Every pull request runs it, docs-only ones too; a push
that changes only `backlog/` or `docs/` does not. The `check` job reports success only when all of
them pass, so it is the one status branch protection requires. Actions are pinned by commit SHA
with the release in a comment, and Dependabot proposes updates. The
configured test command is `python3 tests/run.py` (`[commands] test`): it runs the test modules in
parallel and skips the slow tests, among them the install and upgrade e2e tests. `check --full` runs `[commands] test_full`, `python3 tests/run.py --full`,
which also runs the slow tests. The check also runs the privacy scan and the repository leak gate.

git merges `framework/CHANGELOG.md` with `merge=union`: a release that renames `## Unreleased`
while another branch adds an entry merges without a conflict and keeps both lines. `check` guards
it once here, with the `changelog` job in `[check.extra]`, which also fails when the file is
missing. `changelog_guard = false` turns off the built-in `changelog` step, which installed
projects get by default and which applies the same heading and tag rules. The job fails on a second
`## Unreleased` heading, on one that is not the first `## ` section, and on a `## ` heading with no
blank line above it. Some bad merges leave headings that look normal, so it also fails when a
`## <version>` section has a line that its release tag (`v<version>` or `<version>`) does not: move
the entry under `## Unreleased`. Tag a release commit before merging anything else; without the tag,
check by hand that each entry is in the right section. For a deliberate, reviewed correction of a
released section, run `.ravdo/ravdo changelog accept <version>` and commit `.ravdo-changelog.json`.
For another file that `changelog_check.py <path>` guards, add `--file <path>`. When that record
exists, the built-in `acceptance record` step, which `changelog_guard` does not turn off, fails on
an entry whose file is missing.

### Releasing

A release is the maintainer's decision. With no worker running and no branch waiting to merge:

1. Rename `## Unreleased` in `framework/CHANGELOG.md` to `## X.Y.Z`, and set the same version in
   `framework/VERSION`, `framework/data/config_shape.json` and the pin example in `docs/guide.md`.
   Refresh the managed blocks with `.ravdo/ravdo init --self`.
2. Run `check --full`, commit, push and wait for hosted CI.
3. Test a clone of that commit: a new install, and an upgrade from the previous release.
4. Tag that commit `vX.Y.Z` and push the tag **before any further merge**. The changelog guard
   compares released sections with their tag, so an entry merged earlier would go unnoticed.
5. Create the GitHub release from the tag, then add a new `## Unreleased` heading with the next entry.

### Leak gate

For the leak gate, put one Python regular expression per line in `leak-patterns.local.txt`.
Blank lines are ignored; use inline flags such as `(?i)` for case-insensitive matches.
The existing `*.local.*` ignore rule keeps this file local. Never commit it or its identifying
words. The gate scans tracked working files, staged content, paths, messages and historical content
across all refs, and withholds matching text from diagnostics. Missing patterns produce an explicit
skip (including in CI); invalid, empty or tracked patterns files fail the gate.
