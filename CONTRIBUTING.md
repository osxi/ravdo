# Contributing

ravdo develops itself. This repository is a ravdo project in *self mode*: `.ravdo` is a symlink to
`framework/`, the board is in `backlog/`, and ravdo's own decisions are in `docs/records/`. You
contribute the way ravdo users work, so you also test the process.

## Set up

You need git, [asdf](https://asdf-vm.com) (or mise), and a shell. `.tool-versions` pins Python and
Node.js (Node.js is for the board). A new machine's system `python3` is usually too old (ravdo needs
3.11+, and says so instead of crashing). First run:

```sh
asdf plugin add python
asdf plugin add nodejs
asdf install
.ravdo/ravdo setup
.ravdo/ravdo doctor
```

`asdf install` comes first because `.ravdo/ravdo` itself needs the pinned Python. `ravdo setup`
runs `[commands].setup` from `ravdo.toml`: it repeats `asdf install` (harmless) and installs
`requirements-dev.txt` into that Python. Run it again in each new worktree. Without asdf, install
Python 3.11+ and run `python3 -m pip install -r requirements-dev.txt` yourself. `doctor` ends with a
`fix:` line naming `ravdo setup` when ruff is missing.

Ruff is a development dependency of this repository only; consuming projects need just Python.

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

The README quickstart is tested: `tests/test_readme.py` runs every `.ravdo/ravdo` command in its
`sh` blocks past the dispatch table. When you add or rename a command, update the README too.

## Checks and CI

`format` uses Ruff's formatter; `lint` and the check gate run Ruff's E/F/W/I/B/UP rules.
To apply safe lint fixes, run `.ravdo/ravdo lint --fix`, then format again.
Ruff is a development dependency of this repository only. Consuming projects still need only
Python and choose their own lint and format commands. In self mode, `doctor` reports whether Ruff
is available as information; a missing development tool does not make doctor fail.

GitHub Actions runs the full check on Python 3.11–3.14. The configured test command is
`python3 -m unittest discover -s tests`; it includes the installation e2e tests. The check
also runs the privacy scan and the repository leak gate.

The `changelog` job guards `framework/CHANGELOG.md`, which git merges with `merge=union`: a release
that renames `## Unreleased` while another branch adds an entry merges without a conflict and keeps
both lines. The job fails on a second `## Unreleased` heading, on one that is not the first `## `
section, and on a `## ` heading with no blank line above it. After fixing the headings, move each
entry to the right section: the job cannot tell which release an entry belongs to, and some bad
merges leave headings that look normal.

For the leak gate, put one Python regular expression per line in `leak-patterns.local.txt`.
Blank lines are ignored; use inline flags such as `(?i)` for case-insensitive matches.
The existing `*.local.*` ignore rule keeps this file local. Never commit it or its identifying
words. The gate scans tracked working files, staged content, paths, messages and historical content
across all refs, and withholds matching text from diagnostics. Missing patterns produce an explicit
skip (including in CI); invalid, empty or tracked patterns files fail the gate.
