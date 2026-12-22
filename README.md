# ravdo

**Reusable Agent Verification & Development Orchestration.** A boilerplate for building software with
AI coding agents: a backlog where each task is the contract, decision and implementation records, one
`check` gate, a coordinator that delegates slices to Claude or Codex workers, human gates, and
lessons written down as they happen.

> Status: **0.2.0**. ravdo develops itself; pin a release with `upgrade --to v0.2.0` and see
> [CHANGELOG](framework/CHANGELOG.md) for what each release changes.

## What you need

- Python 3.11+ and git. On an older Python, `ravdo` stops with a one-line message. Working on ravdo
  itself: see [CONTRIBUTING](CONTRIBUTING.md#set-up) (install uv, then `ravdo setup` fetches the
  pinned tools).
- Node.js (`npx`), only for the default Backlog.md board (`ravdo backlog ...`).
- To run a wave: Herdr (the terminal multiplexer workers run in) plus Claude Code or Codex. The kickoff needs only an agent.

## Install in one minute

ravdo is not on your `PATH` and has no package to install. You run it from a clone, once, to
install it *into* your project. After that the project carries its own copy.

```sh
git clone https://github.com/osxi/ravdo.git ravdo
ravdo/framework/ravdo init my-project --yes
cd my-project
```

`ravdo/install.sh my-project --yes` does the same after checking for Python 3.11+ and git; it names
what is missing and writes nothing. It installs no tools. A symlink to it works too, for example
`ln -s "$PWD/ravdo/install.sh" ~/bin/ravdo-install`, and it installs from the real checkout.

`init` creates `my-project` if needed, copies the framework into `.ravdo/`, adds `ravdo.toml`, a
seeded board and a managed block in `AGENTS.md` and `CLAUDE.md`, and commits it all as
`Install ravdo`. Drop `--yes` on a terminal to be asked about name, task prefix, stack and agents.
It never overwrites a file you have. If the install fails, or is stopped by Ctrl-C, SIGTERM or
SIGHUP, before its commit, it removes what it wrote, so you can fix the cause and run it again.
After the commit it keeps the install and names the command that brings the git index up to date.
The detected stack picks a preset (Python, Node, Rails, Rust, Go, Godot 4, or a generic fallback)
that fills in `[commands]`; `.ravdo/ravdo preset conformance` tests your own.

From here on, inside the project, the entry is `.ravdo/ravdo`. Type that every time; there is no
bare `ravdo` command unless you add `.ravdo` to your `PATH` yourself.

## Kickoff

Run these in order:

```sh
.ravdo/ravdo doctor
.ravdo/ravdo ready
.ravdo/ravdo check
```

`doctor` checks tools, configuration, plugins, the board backend and that `.ravdo/` still matches its
lock, reports a newer release, and should end with `doctor: clean`. Use `doctor --offline` to skip
the newer-release check without contacting the release source. Missing tools in `[commands]` and
`[check.extra]` are reported without failing doctor. `ready` shows the
board; a new project has one task, the kickoff. `check` is the single gate; it passes trivially until you
set real commands in `ravdo.toml [commands]` (the seeded `[EN-001] Make check green` task covers that).

Then open your agent (Claude Code or Codex) in the project and say **"run the kickoff"**. The
agent leads: it interviews you in short rounds, then writes the vision and charter, drafts the stack
decision (ADR-0001), and seeds the first tasks. You answer and accept. The script is
`.ravdo/docs/process/kickoff.md`. It ends when `.ravdo/ravdo ready` lists real work.

## A wave

A wave is one round of parallel work. In the agent session (the coordinator), say
"run a wave". It picks disjoint ready tasks, shows you a table of who works on what and waits for
your yes. For each approved task it runs:

```sh
.ravdo/ravdo worker launch 3 parser claude sonnet medium "ADR-0001" ""
```

which opens a Herdr worktree on `feat/<prefix>-3-parser`. Launch and watch use
`[policy].base_branch`, recorded by init. With no setting, they detect origin's default branch
from local Git metadata, then a local `main` or `master`, then the primary worktree's current
branch. Set the policy
explicitly for other local defaults before launching from a feature branch. No fetch is needed.
If an agent needs folder trust, launch
stops and closes its worker pane; the human grants trust manually in that checkout. See
[worker folder trust](framework/worker/README.md) for recovery steps. A startup update prompt is
left open for the human. After either, `.ravdo/ravdo worker resume` sends the contract to the
running agent and claims the task. Workers test first, run
`.ravdo/ravdo check --jobs 4`, commit and write a handoff. You read it with
`.ravdo/ravdo handoff reports/<file>.md`. The coordinator reviews, runs `check --full`, merges
one slice at a time and records what was learned. See `.ravdo/docs/process/wave.md`.

Day to day: `.ravdo/ravdo resume` prints where things stand, `.ravdo/ravdo tasks --brief` lists the board,
`.ravdo/ravdo records new adr "Title"` starts a decision.

`init` also puts a managed block at the top of `.gitattributes` that sets `merge=union` on
`CHANGELOG.md`, so parallel branches that each add an entry merge without a conflict (union keeps
both sides of any overlapping edit to that file, so read it after a merge that edited old lines).
Your own rules stay as they are, and one below the block wins over it. For another file pass
`init --changelog docs/CHANGES.md` (`""` writes no rule); the path, relative to the project root,
goes into `[project] changelog` and the rule into the install commit. In an installed project, set
that key in `ravdo.toml` (`""` removes the block), commit, and run `upgrade --sync-agents`
(below); a release upgrade applies it too.

`check` guards the headings of the same file: it fails on a second `## Unreleased` heading, on one
that is not the first `## ` section and on a `## ` heading with no blank line above it, which a
union merge can leave behind. It also fails when a `## <version>` section has a line that the git
tag `v<version>` (or `<version>`) does not, such as an entry merged after the release; tag a release
before merging more. It reads `[project] changelog` on every run and passes while the file
does not exist. `""` turns the guard off along with the rule. A passing check does not prove that
each entry is in the right release section.

To correct a released section on purpose, review the edit, run
`.ravdo/ravdo changelog accept 1.2.0` and commit `.ravdo-changelog.json`, which records the
section's hash. `check` passes the section while it stays that way; a later entry in it still
fails. If the section goes back to the released text, `check` fails until you delete its entry from
that file; it also fails on an entry whose version has no section left in the changelog, and on an
entry whose file is no longer in the project (this one also with the guard turned off). For another
file, which a `[check.extra]` job guards with `changelog_check.py docs/NOTES.md`, add
`--file docs/NOTES.md` to the command. Details:
[checks.md](framework/docs/process/checks.md#accepting-a-reviewed-correction).

To turn off only the guard and keep `merge=union`, add this to `ravdo.toml` (if the file already
has a `[check]` table, put the line in it):

```toml
[check]
changelog_guard = false
```

`check` then has no `changelog` step; the `.gitattributes` rule stays, so look over the changelog
after merges yourself. The `acceptance record` step, present when `.ravdo-changelog.json` exists,
stays.

## Upgrade

```sh
.ravdo/ravdo upgrade --check
.ravdo/ravdo upgrade [--to vX.Y.Z] [--from path-or-url] [--force]
.ravdo/ravdo upgrade --sync-agents [--from path-or-url]
```

`--check` reports the installed and available versions, any managed files you edited and the
changelog entries in between, and changes nothing. A real upgrade needs a clean tree. It replaces
`.ravdo/`, refreshes the managed blocks (adding the `.gitattributes` one if missing), runs the
migrations newer than your version in order, rewrites the lock and commits
`Upgrade ravdo vA -> vB`. Your `ravdo.toml`, `docs/` and `backlog/` are left alone.
If you edited a managed file the upgrade stops and lists it; `--force` overrides and then lists the files it replaced (their old contents are in the commit before
the upgrade commit). In ravdo's own
repo it prints `self-hosted: nothing to upgrade`.

If updating the git index fails after the upgrade or `--sync-agents` commit, the commit stays.
Upgrade names a command that repairs the index for the committed paths and keeps other staged
changes. If git reports an `index.lock`, resolve it as git directs before running the command.

An upgrade or `--sync-agents` that fails (migration, file write or rejected commit), or is
ended by Ctrl-C, SIGTERM or SIGHUP before its commit, does not restore the tracked files itself.
It prints the `git` command that puts the tree back (it also removes files created since the
upgrade began); run it from any directory, then upgrade again. A local price override keeps its
earlier contents. After the commit, the commit stays and the index repair above is named.
A closed terminal cannot show either command, and SIGKILL shows nothing: the upgrade leaves a note
in the git directory, so the next `upgrade` and `doctor` print the restore command while the tree
is still changed and HEAD is where the upgrade began (the command removes the note).

After editing `[project] agents` in `ravdo.toml`, commit it and run `upgrade --sync-agents` (with
`--from` when the install came from a local checkout). At the installed version it adds the selected
agents' files, removes the others' worker files and `CLAUDE.md`'s ravdo block (the file too when
nothing else is in it; your own text stays) and commits `Sync ravdo agent files`. A normal upgrade
applies the same rule to a `CLAUDE.md` in a project without claude. One that is the same file as
`AGENTS.md` (a link either way) is left alone, so `AGENTS.md` keeps its block.
With claude enabled, `init`, `upgrade` and `upgrade --sync-agents` also keep the AGENTS.md
block when these paths share a file (a symlink in either direction or a hard link).

## Known limitations

- `init` fails with a Python traceback, not a clear message, when an answer such as `--name` is not
  valid UTF-8. It writes nothing.
- A second Ctrl-C while a failed `init` is removing its files can leave some of them behind.
- An `upgrade` ended by SIGKILL loses the local price override
  (`.ravdo/data/telemetry_prices.local.json`); the restore command does not bring it back.

## FAQ

**`ravdo: command not found`.** Use `.ravdo/ravdo` from the project root, or `ravdo/framework/ravdo`
from the clone.

**`doctor` says npx is missing.** Install Node.js, or choose another board backend with
`init --board-backend`.

**`check` says `skip lint` / `skip test`.** No command is set in `ravdo.toml [commands]`. A skipped
gate is not a pass; set the commands.

**Can I use my own board, check runner or records store?** Yes. Each is a plugin seam; see
`.ravdo/docs/process/plugins.md`.

**Is anything sent anywhere?** Not by default. Worker telemetry stays in your project (`telemetry prices` is the one command that reads public pages, and only when you run it); `reports/` is ignored by
git. `.ravdo/ravdo scan` keeps secrets and personal data out of the repo and runs inside `check`.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md) to work on ravdo itself. MIT licensed; see `LICENSE`.
For the why, read `docs/product/vision.md`.
