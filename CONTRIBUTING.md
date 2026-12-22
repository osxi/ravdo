# Contributing

ravdo develops itself. This repository is a ravdo project in *self mode*: `.ravdo` is a symlink to
`framework/`, the board is in `backlog/`, and ravdo's own decisions are in `docs/records/`. You
contribute the way ravdo users work, so you also test the process.

## Set up

You need git, [asdf](https://asdf-vm.com) (or mise), [uv](https://docs.astral.sh/uv/), and a shell.
`.tool-versions` pins Python and Node.js (Node.js is for the board). A new machine's system
`python3` is often too old (ravdo needs 3.11+, and says so instead of crashing). Install uv with
[Astral's standalone installer](https://docs.astral.sh/uv/getting-started/installation/), which puts
`uv` and `uvx` in `~/.local/bin`; that folder must be on `PATH`. First run:

```sh
asdf plugin add python
asdf plugin add nodejs
asdf install
.ravdo/ravdo setup
.ravdo/ravdo doctor
```

`asdf install` comes first because `.ravdo/ravdo` itself needs the pinned Python. `ravdo setup`
runs `[commands].setup` from `ravdo.toml`: it repeats `asdf install` (harmless) and runs the pinned
ruff once through `uvx`, which downloads it the first time. Setup, format and lint set
`UV_CACHE_DIR=.uv-cache`: each worktree has its own ignored cache, writable by sandboxed workers.
The first run in each worktree needs network access to fetch ruff. Without asdf, install Python
3.11+ and uv; `format` and `lint` then work without a setup step.

Ruff and uv are development tools of this repository only. ravdo uses only the standard library at
runtime, and consuming projects never need uv. Credits are in `CREDITS.md`.

## Find work

```sh
.ravdo/ravdo ready
.ravdo/ravdo backlog task RV-N --plain
```

The task is the contract: objective, scope, acceptance criteria. Stay inside it and file a
follow-up task for anything else. Tasks labelled `lane-human` and `needs-decision` wait for the
maintainer. Read `AGENTS.md` and any decision record the task names (`docs/records/README.md`).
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

Commit on a branch with a clear message. Do not push to the main branch directly.

## Run waves on this repo

The maintainer's session acts as coordinator and follows `.ravdo/docs/process/wave.md`: pick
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
`setup`, `format` and `lint` together (a test holds them equal). Consuming projects choose their own
lint and format commands. A missing development tool does not make `doctor` fail.

GitHub Actions runs the full check on Python 3.11 (the floor) and 3.14 (the newest). The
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

For the leak gate, put one Python regular expression per line in `leak-patterns.local.txt`.
Blank lines are ignored; use inline flags such as `(?i)` for case-insensitive matches.
The existing `*.local.*` ignore rule keeps this file local. Never commit it or its identifying
words. The gate scans tracked working files, staged content, paths, messages and historical content
across all refs, and withholds matching text from diagnostics. Missing patterns produce an explicit
skip (including in CI); invalid, empty or tracked patterns files fail the gate.
