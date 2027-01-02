# Guide

The detail behind the [README](../README.md).

- [What you need](#what-you-need)
- [Install](#install)
- [Kickoff](#kickoff)
- [Replace existing tooling](#replace-existing-tooling)
- [A wave](#a-wave)
- [Day to day](#day-to-day)
- [Changelog merges](#changelog-merges)
- [A private workflow repository](#a-private-workflow-repository)
- [Several coordinators](#several-coordinators)
- [Keep ravdo's files out of git](#keep-ravdos-files-out-of-git)
- [Upgrade](#upgrade)
- [Troubleshooting](#troubleshooting)
- [Known limitations](#known-limitations)
- [FAQ](#faq)

## What you need

- Python 3.11+ and git.
- Claude Code or Codex.
- Node.js (`npx`), only for the default Backlog.md board. With asdf, set a default version before
  you install ravdo.
- [Herdr](https://herdr.dev) (optional), an app that shows each worker of a wave in its own pane.
  Without it, workers run [in the background](#with-or-without-herdr).

To work on ravdo itself, see [CONTRIBUTING](../CONTRIBUTING.md#set-up).

## Install

There is no package to install. You clone ravdo and run it once to install it *into* your project.
After that the project has its own copy in `.ravdo/`. Git tracks the version and checksum of that
copy, not its files, unless you [ask for them](#keep-ravdos-files-out-of-git).

```sh
git clone --depth 1 --branch v0.8.0 https://github.com/osxi/ravdo.git ravdo
ravdo/framework/ravdo init my-project --yes
cd my-project
```

`init` does the following:

- fetches the release it is about to pin, once per version and computer, and says from where;
- creates `my-project` if needed and copies the framework into `.ravdo/`, where git tracks three
  files and ignores the rest;
- adds `ravdo.toml`, a starter board, and a managed block in `AGENTS.md` and `CLAUDE.md`;
- commits it all as `Install ravdo`.

If it cannot get the release, it writes nothing and says what to do. **To install without a
network**, or to have ravdo's files in your repository, add `--framework committed`.

Clone a release, as above, and not the main branch, which can be ahead of it: `init` does not pin
a version that your other clones could not get. To start another project with a newer release,
delete the `ravdo` folder and clone that one. An existing project needs no clone to
[upgrade](#upgrade).

It never overwrites a file you have. Leave out `--yes` to be asked about the name, task prefix,
stack and agents.

The detected stack picks a preset (Python, Node, Rails, Rust, Go, Godot 4, or a generic fallback)
that fills in `[commands]` in `ravdo.toml`. To test a preset of your own, run
`.ravdo/ravdo preset conformance`.

`ravdo/install.sh my-project --yes` does the same install, but first checks for Python 3.11+ and git
and names what is missing. You can symlink to it, for example `ln -s "$PWD/ravdo/install.sh"
~/bin/ravdo-install`.

Inside the project, the command is always `.ravdo/ravdo`. There is no bare `ravdo` command unless
you add `.ravdo` to your `PATH` yourself.

## Kickoff

Run these in order:

```sh
.ravdo/ravdo doctor
.ravdo/ravdo ready
.ravdo/ravdo check
```

- `doctor` checks your tools, configuration, plugins and board, and that nobody has edited
  `.ravdo/`. It also reports a newer release; `doctor --offline` skips that lookup. It should end
  with `doctor: clean`. A missing or broken `npx` is reported too, but does not fail it. With a
  preset, a lint, format or test tool that is missing or does not run fails it: install the tool, or
  run `.ravdo/ravdo setup` when the line says so. Missing tools from your own `[commands]` and from
  `[check.extra]` are reported but do not fail it.
- `ready` shows the tasks you can start. A new project has one, the kickoff.
- `check` runs your lint and tests plus ravdo's own checks. An existing project may fail it on
  [an email address](#check-reports-an-email-address). Until `ravdo.toml [commands]` has real
  commands it passes without testing your code. In an existing project, the seeded
  `[EN-001] Make check green` task covers that; in a new one, the kickoff does.

Then open your agent in the project and say **"run the kickoff"**. It interviews you in short
rounds, writes the vision and charter, drafts the stack decision (ADR-0001) and adds the first
tasks. You answer and accept. The kickoff is over when `.ravdo/ravdo ready` lists real work. The
agent's script is `.ravdo/docs/process/kickoff.md`.

## Replace existing tooling

A project may already have its own check script, task board or decision records. Move it to ravdo in
these steps.

1. **Baseline.** Get the old full check green first, and pin the versions of your tools. Save the
   result, the list of test ids and the task list, so you have something to compare with.
2. **Map.** Decide where each old command and rule goes: `[commands]` or `[check.extra]` in
   `ravdo.toml`, a plugin, your own part of `AGENTS.md`, or nowhere.
3. **Rehearse.** Do the next three steps in a throwaway clone first.
4. **Install.** Run `init` as in [Install](#install), on a clean tree at the repository root. Then set
   `[commands]` and `[check.extra]` from your map.
5. **Sync records.** If you already had a records index, `init` keeps it, and `check` reports it
   stale until you run `.ravdo/ravdo records sync`. Read what sync changed, then commit it.
6. **Compare.** Run the old check and `.ravdo/ravdo check --full`. Compare the test ids, the task
   list and the records with your baseline. An old tool may reject ravdo's records index.
7. **Delete.** Remove the old tooling in its own commit, so you can revert it alone. Then run the
   full check and your CI again.

**The kickoff.** Skip it when your project already has its vision, working agreements, decisions and
a board with real work. `init` still tries to add a kickoff task. If it added one, archive it with
`.ravdo/ravdo backlog task archive <id>`.

**Board warnings.** Old tasks often have no type, or a priority that disagrees with their `P` label.
These are warnings and do not fail anything. `ready` and `check` print how many there are, and
`.ravdo/ravdo ready --warnings` lists them. A `board problem` line is different: it fails `ready`,
so fix it.

**Old records and word budgets.** `check` also measures the CIRs and task descriptions you already
have, finished ones included. If some are already too long, run
`.ravdo/ravdo docs-budget --baseline` and commit `.ravdo-docs-budget.json`: they pass at their
present size, while new ones, and any of these that grows, still fail. Running it again accepts
whatever is over budget then, so review the file's diff. The limits are under
`[docs_budget]` in `ravdo.toml`; the [defaults](../framework/docs/process/checks.md) are listed
with the other checks.

## A wave

A wave is one round of parallel work. Say "run a wave" and your agent becomes the coordinator:

1. It picks ready tasks that do not overlap, shows you who would work on what, and waits for your
   yes.
2. For each approved task it launches a worker in its own git worktree, on a branch such as
   `feat/<prefix>-3-parser`:

   ```sh
   .ravdo/ravdo worker launch 3 parser claude sonnet medium "ADR-0001" ""
   ```

3. Workers write tests first, run `.ravdo/ravdo check --jobs 4`, commit and write a handoff, which
   you can read with `.ravdo/ravdo handoff reports/<file>.md`. Codex workers leave the commit to the
   coordinator, who reads the diff first.
4. The coordinator reviews each handoff and diff and takes one slice at a time: it merges it in a
   temporary worktree, runs `check --full` there, moves your main branch only when that passed, and
   records what was learned.

In Herdr, two startup prompts are left for you to answer: folder trust and an agent's own update
prompt. See [Troubleshooting](#a-worker-did-not-start). The full playbook is
`.ravdo/docs/process/wave.md`.

### With or without Herdr

If Herdr is installed, each worker runs in a Herdr pane that you can watch and type in. If not, each
worker runs as a background process with no window. `worker launch` says which one it picked and why.
To choose yourself, set this in `ravdo.toml`:

```toml
[worker]
launcher = "headless"   # or "herdr"
```

Without a window, `.ravdo/ravdo worker read 3` shows what a worker is doing, and
`.ravdo/ravdo worker send 3 "<message>"` gives it a correction once it has stopped working. Its
worktree is in `.ravdo-worktrees/` beside your project, and its log in `reports/workers/`.

### The worker sandbox

Claude workers run in an operating-system sandbox: they write only in their worktree, have no network
once `setup` has run, and cannot move a branch. macOS has what it needs. Linux needs two packages:

```sh
sudo apt install bubblewrap socat
```

`.ravdo/ravdo doctor` says whether the sandbox runs. If it cannot, `worker launch` stops and says why.
On macOS a worker can still read and change the temp files of Claude Code sessions that start after
it, and tests that need `ps` or a local port fail in the worker
([what differs](../framework/docs/process/worker-sandbox.md#on-macos)). To run without the sandbox on
purpose, set this in `ravdo.toml`:

```toml
[worker]
sandbox = "off"
```

If your tools keep a cache outside the project (Go, Cargo), list it in `sandbox_write`. The commands
you run on a worker's branch, `check` included, run outside the sandbox. What it covers, and what
it does not, is in [worker-sandbox.md](../framework/docs/process/worker-sandbox.md).

### Codex workers

The default settings allow only Claude models. To use Codex workers, add your Codex model to
`ravdo.toml`, commit it, and name the tasks you want Codex to take:

```toml
[models]
allowed = ["opus", "sonnet", "haiku", "<your-codex-model>"]
```

Codex runs its workers in a sandbox with no network, and ravdo turns its approval requests off: a
command that the sandbox refuses fails. `worker launch` runs your `setup` command first, while there
is a network, so let it install what `format`, `lint` and `test` need. A test that needs a localhost
port or `ps` can fail there; you run the full check after you have read the worker's diff.

### Base branch

`init` records the branch that workers start from in `[policy].base_branch`. Without
it, ravdo tries origin's default branch as your local Git knows it, then a local `main` or `master`,
then the primary worktree's current branch. If your default branch has another name, set the policy
before you launch from a feature branch.

## Day to day

| Command | What it does |
| --- | --- |
| `.ravdo/ravdo resume` | Prints where things stand and which close-out steps are still owed, with the command for each |
| `.ravdo/ravdo tasks --brief` | Lists the board |
| `.ravdo/ravdo records new adr "Title"` | Starts a decision record |

## Changelog merges

Parallel branches that each add a changelog entry would normally conflict. `init` avoids that with a
managed block in `.gitattributes` that sets `merge=union` on `CHANGELOG.md`, which keeps both sides.
Your own rules stay, and one below the block wins over it.

A union merge can also leave a duplicate heading or put a new entry in a released section, so
`check` looks for both. It compares each released section with its git tag: tag a release before you
merge anything else. A passing check does not prove that every entry is in the right section, so
read the file after a merge that edited old lines.

| To | Do this |
| --- | --- |
| Use another file | `init --changelog docs/CHANGES.md`, or set `[project] changelog` in `ravdo.toml` |
| Turn off the merge rule and the guard | Set `[project] changelog` to `""` |
| Turn off only the guard | Set `changelog_guard = false` under `[check]` |
| Correct a released section | Review the edit, run `.ravdo/ravdo changelog accept 1.2.0` and commit `.ravdo-changelog.json` |

In an installed project, commit a change to `[project] changelog` and run `.ravdo/ravdo upgrade
--sync-agents` to update `.gitattributes`. The exact rules are in
[checks.md](../framework/docs/process/checks.md#changelog-headings-and-released-sections).

## Language statistics

The same managed block marks `.ravdo/` as `linguist-vendored`, so GitHub leaves ravdo's files out of
your project's language bar. Their diffs still show. The line stays when the changelog rule is off.

## A private workflow repository

By default the board, decision records, process docs, `ravdo.toml` and agent instructions sit in your
project's repository, so whoever can read the code can read how it is made. You can keep them in a
second, private repository instead. It is off unless you ask for it.

**Use it** when the code is public, or shared with people who should not see your plans, models and
working rules. **Leave it off** otherwise, because it costs something:

- there are two repositories to push;
- without the workflow repository `ravdo check` cannot run, so CI needs a read-only key for it, and an
  outside contributor runs your test command directly.

The code repository still shows that you use ravdo: it keeps two short stubs as `AGENTS.md` and
`CLAUDE.md`, which tell an agent to run `.ravdo/ravdo instructions`, and three small files in
`.ravdo/`: the command, an ignore file and `pin.json`, the ravdo version with its checksum.

The first command in a clone fetches that version with git, checks it against the checksum and
unpacks it in `.ravdo/`, where git ignores it. That needs the network once per version: your other
clones, worktrees and workers use the copy in `~/.cache/ravdo`. Files that do not match the pin
never run.

### Start a new project this way

```sh
ravdo/framework/ravdo init my-project --workflow my-project-workflow
```

The folder must be outside the project. `init` asks the same question when you run it without
`--yes`; leave it empty for one repository.

### Switch an existing project

1. Upgrade ravdo, commit everything, finish and close your workers, remove other worktrees and check
   out your base branch.
2. From the project root, name a folder outside the project. It may be missing, empty or a clean
   clone of an empty private repository:

   ```sh
   .ravdo/ravdo workflow external ../my-project-workflow
   .ravdo/ravdo check
   ```

3. Give the workflow repository a **private** remote and push both repositories.
4. In every other clone, pull, clone the workflow repository too and run
   `git config ravdo.workflow /absolute/path/to/it`. A clone that ran ravdo before still has a
   `telemetry/` folder, and may have other ignored files where the board and records were. Nothing
   ignores them there now, so move what you want to keep into the workflow clone and delete the rest
   before you commit anything. In CI, check the workflow repository out outside the code checkout and
   set `RAVDO_WORKFLOW` to its path. To save the download there too, cache the folder `RAVDO_CACHE`
   names.

The command moves the files, commits in both repositories and changes nothing if it has to refuse.
It refuses, for example, when it cannot fetch the ravdo you have installed: it pins only what
another clone can get as well.
It also refuses, in both directions, while a `worker finish` or `close` has stopped part way: run
`.ravdo/ravdo worker finish <ID>` again first.
**Git history keeps the old copies:** anyone with the code repository can still read the files in
earlier commits. ravdo never rewrites history.

From then on, edit instructions, records and the board in the workflow folder and commit them there.
Commit messages in the code repository leave out task ids and branch names; `check` fails on an
unpushed one that has a task id. `upgrade` commits the new pin in the code repository and leaves its
changes to the workflow (instructions, migrations) for you to commit there.

To go back, run `.ravdo/ravdo workflow internal` and push both repositories. The framework stays
pinned; `.ravdo/ravdo framework commit` commits its files again if you want that. In every other
clone, run `git config --unset ravdo.workflow` before you pull, and remove `RAVDO_WORKFLOW` from CI;
otherwise every command there stops because the workflow folder has no `ravdo.toml`.

What moves, what `check` guards and what is not covered yet are in
[plugins.md](../framework/docs/process/plugins.md#separate-workflow-folder).

## Several coordinators

One coordinator per project is the default. With `shared_main`, several clones can each have one: two
people, or your desktop and your laptop. They share one main branch, and whoever pushes first owns a
task or an id. It works with one repository and with a
[private workflow repository](#a-private-workflow-repository), and needs ravdo v0.7.0 or newer in
every clone.

### Turn it on

Do this once, in the clone that has a coordinator now.

1. Finish or close your running workers. A task claimed before this has no owner that ravdo knows.
2. In `ravdo.toml`, add `shared_main` to the `[policy]` table that is there already, and change
   `push_after_integrate` to true. The second key lets a coordinator push each slice that passed the
   full check, without asking you. The table then has these two lines among its others:

   ```toml
   [policy]
   shared_main = true
   push_after_integrate = true
   ```

3. Commit it and push main with an upstream: `git push -u origin main`, or your main branch's name. With
   a private workflow repository, `ravdo.toml` is there: commit it there, and push both repositories
   this way.
4. Run `.ravdo/ravdo doctor`. It should print
   `ok      shared main: other clones may have a coordinator`.

### Set up another coordinator

On the other machine, or in another folder:

1. Clone the project and go into it. A clone has its upstream already.
2. Only with a private workflow repository: clone that too, outside the project, and link it with its
   absolute path. Every clone of the project needs a workflow clone of its own.

   ```sh
   git clone git@git.example.com:me/my-project-workflow.git ../my-project-workflow
   git config ravdo.workflow "$(cd ../my-project-workflow && pwd)"
   ```

3. Check that you may push to main, in both repositories if there are two. ravdo pushes there directly
   and opens no pull requests.
4. Give the clone a git name that tells it apart, also when both are yours: a refused launch names the
   owner by it. Set it in the workflow clone if there is one, because claims are committed there.

   ```sh
   git config user.name "Sam (laptop)"
   ```

5. Copy over what git ignores and your checks need, such as `.env` or `*.local.*` files.
6. Run `.ravdo/ravdo setup` if the project has a setup command, then `.ravdo/ravdo doctor`, which
   should print the `shared main` line, and `.ravdo/ravdo check`.
7. Open your agent there and say "run a wave". The project had its kickoff already.

### Work side by side

- **Pull before you pick**, in both repositories if there are two: `ready` shows the board of your
  own clone. `worker launch` fetches by itself, so an old board cannot give you a task that is taken,
  and the worker starts on the newest code. With a private workflow repository it moves the main branch
  of your code checkout forward for that. If it cannot, for example because a file you edited is in the
  way, it says so and has claimed nothing.
- **`worker launch` claims first.** It pushes the claim and then starts the worker. If the other clone
  has the task, it stops, names the owner and has started nothing. Pick another task.
- **`worker finish` lands on what the others pushed.** It merges their work with yours, runs the full
  check on the result and pushes that. When another push comes first, it does so again, up to three
  full checks. Then it stops with nothing landed: run it again when less is landing.
- **Share a new task or record** with `.ravdo/ravdo worker commit <ID>`, where the ID is any task's.
  Until it is pushed its number can change: when the other clone pushed the same one first, yours gets
  the next free one, and a line such as `renumbered: MP-9 -> MP-10` says so. Look at each line that
  follows `check by hand`.
- **After a stop** run the same command again. If it names a folder with a conflict, resolve and commit
  there first. Never force-push main.

### What is refused

`worker launch`, `resume`, `finish` and `commit` stop in one line, and `doctor` says the same:

| Refused | Do this |
| --- | --- |
| The `sqlite` board, one binary file that git cannot merge | Use `backlog-md` or `flat-files` |
| `push_after_integrate` is not true | Set it to true: work that is not pushed never reaches the others |
| Main has no upstream, in either repository | `git push -u origin <branch>` |

They also stop when the remote does not answer. `worker launch` and `worker commit` stop when you have
unpushed commits with more than board and records files, because those have not passed a full check: let
the next `worker finish` land them, or check and push them yourself.

### What the clones do not share

Only what git pushes is shared: code, board, claims and records. Each clone, or each machine, keeps
for itself:

- **Workers.** Their worktrees, logs and handoffs are where they were launched. Only that clone can
  resume or finish them, so finish your workers before you change machines.
- **Limits.** `max_workers`, `max_codex` and `codex_starts_per_hour` are counted per clone: two clones
  can run twice as many.
- **Telemetry.** Costs, outcomes and model suggestions come from the slices finished in that clone.
- **`reports/`**, which also holds the notes that say which claims are this clone's. Do not delete it
  while a task is In Progress.
- **Git settings**, such as the link to the workflow repository and a
  [mirror of ravdo](#get-ravdo-from-a-mirror-or-a-private-repository), and other ignored files.

Merging stays the bottleneck: slices land one after another, and each one that meets new code needs
another full check. More coordinators help when workers take much longer than the check.

The rules in full, and rarer cases, are in
[integration.md](../framework/docs/process/integration.md#shared-main-branch).

## Keep ravdo's files out of git

A new project *pins* ravdo. Git tracks three files in `.ravdo/`: the command, an ignore file and
`pin.json`, which holds the version and its checksum. Your board, records and `ravdo.toml` are in git
as usual.

A project made by v0.6.0 or older, or with `init --framework committed`, has about 180 ravdo files in
git instead, and an upgrade changes many of them. It stays that way until you switch it. (One with a
private workflow repository always has a pin.) Either kind can become the other:

```sh
.ravdo/ravdo framework pin       # git tracks the version and checksum
.ravdo/ravdo framework commit    # git tracks all files again; works offline
```

Commit everything first, close your workers, remove other worktrees and check out your base branch.
Each command makes one commit, or refuses and changes nothing. `pin` refuses, for example, when you
edited a file in `.ravdo/`, or when the release cannot be fetched. `upgrade` never switches: it
changes the pin of a pinned project and the files of a committed one.

**What a pin costs:**

- The first ravdo command for a version on a machine fetches it, so it needs the network. Without it,
  the command stops with a message.
- Your project depends on the source keeping its release tags. Name a
  [mirror](#get-ravdo-from-a-mirror-or-a-private-repository) if you want your own copy.
- A pull request that upgrades ravdo shows a version and a checksum, not ravdo's code. See
  [how to review one](#review-a-changed-pin).
- Git history stays as it is, so the repository does not get smaller. Each checkout still has the
  files on disk.

**Scripts and CI steps run a ravdo command before they use a path in `.ravdo/`.** In a new clone or
worktree, and after you change to another commit, `.ravdo/docs/`, `.ravdo/presets/` and the rest are
missing or old until then. `.ravdo/ravdo version` is enough.

### Fill the cache in CI and on an offline machine

All checkouts of a user share one cache, `~/.cache/ravdo`. Once a version is in it, no checkout needs
the network for that version.

- **CI** fetches the release in each job. To save that, set `RAVDO_CACHE` to an absolute path, let
  your CI keep that folder between runs, and use `.ravdo/pin.json` as the key.
- **An offline machine, or an agent sandbox without a network:** run `.ravdo/ravdo version` in the
  project while it is online, or copy `~/.cache/ravdo` from a computer that has the version. A local
  clone of ravdo works as well: `git config ravdo.source /absolute/path/to/ravdo`. Files that do not
  match the checksum are never used.
- **ravdo's own workers** need nothing: `worker launch` unpacks ravdo before the sandbox starts.
- If a machine must work offline from a fresh clone, keep the framework committed.
- **`init` without a network** pins a release that is in the cache. If it is not, use
  `--framework committed`.

### Older commits

You can check out, bisect and merge commits from before the pin. Git replaces the unpacked files, and
ravdo keeps the rest out of `git status` and `git add -A` with a line in `.git/info/exclude`. Files
that the older commit does not have stay in `.ravdo/`, and `doctor` there reports them. To clear them,
run this in the project root:

```sh
git clean -fdxq -e telemetry_prices.local.json -- .ravdo
```

It deletes everything in `.ravdo/` that git does not track, except your own telemetry prices. The next
ravdo command on a pinned commit unpacks what it needs.

### A switch or a merge that stopped

- **The switch was killed**, for example by a power cut. `check` and `doctor` say so. The same
  command finishes the switch, and the other one undoes it. After an error or Ctrl-C there is nothing
  to do: the command has put everything back.
- **A merge conflict in `.ravdo/pin.json`.** Every command stops and prints how to take one side. Take
  `pin.json` and `.ravdo/ravdo` from the same side, usually the one with the newer version. This takes
  the other branch's; write `HEAD` instead of `MERGE_HEAD` for yours:

  ```sh
  git checkout MERGE_HEAD -- .ravdo/pin.json .ravdo/ravdo
  ```

### Get ravdo from a mirror or a private repository

ravdo comes from its public repository unless you name another one, a URL or the absolute path of a
local clone:

```sh
git config ravdo.source git@git.example.com:tools/ravdo.git
```

In CI, set `RAVDO_SOURCE`. Each clone sets its own, because no tracked file names it. git fetches it,
so your SSH key or credential helper is used; ravdo never asks for a password. The repository needs
ravdo's release tags with unchanged contents: the checksum is the same wherever it comes from.

### A pin with a commit

`pin.json` normally holds a version and a checksum. It also holds a `commit` when the project uses a
ravdo that is not a release. Such a pin needs a source that you name, in each clone and in CI. Without
one every command stops before it fetches or runs anything, and prints two ways to go on:

- **Move the pin to a release.** The printed command clones ravdo next to your project and runs its
  `upgrade` from there, which commits the new pin. Delete the `ravdo-release` folder afterward.
- **Name the source** with `git config ravdo.source`, or `RAVDO_SOURCE` in CI.

The public address, `https://github.com/osxi/ravdo.git`, counts as a named source. Naming it means that
you accept any commit a pin names there, not only releases, now and after every later change of the
pin. So review each new pin before you run a command on it, and take the setting back with
`git config --unset ravdo.source` once the pin is a release again. `framework pin`,
`workflow external` and `init` may have stored a source in your clone:
`git config ravdo.source` shows it.

### Review a changed pin

A changed pin changes the code that runs on your computer and in CI. Before you run any ravdo command
on a branch that changes `.ravdo/`:

1. Look at `.ravdo/pin.json`. It should have a `version` and a `sha256`, and no `commit`.
2. Fetch that release yourself and print its checksum. In the project, with the pin's version:

   ```sh
   git clone -q --depth 1 --branch v0.8.0 https://github.com/osxi/ravdo.git ../ravdo-release
   python3 -I -c 'import runpy; r = runpy.run_path("../ravdo-release/framework/ravdo"); print(r.get("checksum")(r.get("entries")("../ravdo-release/framework")))'
   ```

   It must equal the pin's `sha256`.
3. `.ravdo/ravdo` runs before anything is checked, so compare it too. This must print nothing:

   ```sh
   git diff --no-index ../ravdo-release/framework/ravdo .ravdo/ravdo
   ```

For a pin with a commit, read that commit in the repository you trust to have it; the checksum only
says that you get the same files.

## Upgrade

ravdo is pre-1.0: pin a release with `upgrade --to v0.8.0`, and read the
[changelog](../framework/CHANGELOG.md) first.

```sh
.ravdo/ravdo upgrade --check
.ravdo/ravdo upgrade [--to vX.Y.Z] [--from path-or-url] [--force]
.ravdo/ravdo upgrade --sync-agents [--from path-or-url]
```

`--check` changes nothing. It shows the installed and available versions, the changelog entries in
between, and any managed files you edited.

A real upgrade needs a clean tree. It replaces `.ravdo/`, refreshes the managed blocks, runs any
migrations and commits `Upgrade ravdo vA -> vB`. Your `ravdo.toml`, `docs/` and `backlog/` are left
alone, except that git stops tracking ravdo's own links to records in `backlog/`. They stay on disk.

If you edited a managed file, the upgrade stops and lists it. `--force` replaces it anyway; the old
contents are in the commit before the upgrade.

A file of your own in `.ravdo/` that git does not track stops the upgrade even with `--force`, because
no commit has it.

In a project with a [pin](#keep-ravdos-files-out-of-git) the upgrade changes the pin instead of
`.ravdo/`'s files. With a [private workflow repository](#a-private-workflow-repository) the workflow
folder must be clean too. If you edited a file in a pinned `.ravdo/`, every command stops and names
it, `upgrade --force` included. Git has no copy of your edit: move it elsewhere, then delete
`.ravdo/unpacked.local.txt` to get the original back.

### Change which agents a project uses

Edit `[project] agents` in `ravdo.toml`, commit it and run `upgrade --sync-agents`. Add `--from` if
you installed from a local checkout, and `--to` with your installed version if a newer release is
out. This adds files for the agents you selected, removes the others' worker files and commits `Sync
ravdo agent files`.

Without Claude, ravdo's block is removed from `CLAUDE.md`, and the file too if nothing else is in
it. Your own text stays. If `CLAUDE.md` and `AGENTS.md` are the same file through a link, the block
for `AGENTS.md` is kept.

## Troubleshooting

### `check` reports an email address

The privacy scan fails `check` on an address outside the reserved example domains, such as the
`author` in `package.json`. The finding names the file and line, not the address. If the address may
stay in the repository, allow it in `ravdo.toml`:

```toml
[privacy]
allow_emails = ["<address or @domain>"]
```

If `ravdo.toml` already has a `[privacy]` table, add the key to it. An entry matches the end of an
address, whatever its case, so start a domain with `@`. In a file with comments you can instead mark
the line with `privacy-ok`. Neither is for secrets: remove those, and replace one that was committed.

`check` still runs your lint and tests when the scan finds something, and fails at the end.

### An install failed

If `init` fails or is stopped before its commit, it removes what it wrote. Fix the cause and run it
again. After the commit it keeps the install, and names the command that brings the git index up to
date.

### An upgrade failed

If an upgrade or `--sync-agents` stops before its commit, it does not restore your files itself. It
prints a `git` command that does. The command also removes files created since the upgrade began.
Run it from any directory, then upgrade again.

If you missed the message, for example because the terminal closed, run `.ravdo/ravdo doctor`. It
prints the command again while the tree is still half-upgraded and HEAD has not moved. If
`.ravdo/ravdo` itself is gone, run `git restore --staged --worktree .ravdo` first.

### The git index is out of date after an upgrade

The upgrade's commit is safe. Run the repair command it printed; your other staged changes are kept.
If git reports an `index.lock`, resolve that first, as git directs.

### A worker did not start

Without Herdr, the failed launch prints the agent's last message and the path of its log. Fix the
cause, such as a sign-in that has expired, and run the `resume with:` command it printed.

With Herdr, a prompt is usually waiting for you:

- **Folder trust.** The launch stops, closes the worker's pane and prints the checkout path. Open
  that checkout in a Herdr pane, start the agent with the same model and effort, and accept the
  trust dialog if you trust the files. For a Claude worker use the start command that `worker resume`
  prints; it carries the sandbox flags.
- **An update prompt.** The pane stays open. Answer the prompt there.

Once the agent is waiting for input, go back to your main checkout and run the `resume with:`
command that the failed launch printed. It sends the task and claims it. Do not repeat `worker
launch` with the same slug.

If the task text is already in the agent's input box but was not sent, submit it there and claim the
task by hand. `worker resume` would send it twice.

More detail: [worker folder trust](../framework/worker/README.md) and [resuming a
launch](../framework/docs/process/delegation.md#resuming-a-launch-that-did-not-start).

## Known limitations

- `worker finish` merges locally and does not open pull requests. If your main branch accepts only
  pull requests and you may not push to it, you cannot finish a slice with ravdo
  ([ADR-0010](records/adr/0010-ravdo-merges-locally-and-does-not-open-pull-requests.md)).
- `init` fails with a Python traceback, not a clear message, when an answer such as `--name` is not
  valid UTF-8. It writes nothing.
- When `npx` is an asdf shim and no Node.js version is set for the project, `init` warns that it
  skipped the kickoff task and the board starts empty. `doctor` reports that `npx` does not run. Set
  a Node.js version, then create the task with the command in the warning.
- A second Ctrl-C while a failed `init` is removing its files can leave some of them behind.
- An `upgrade` ended by SIGKILL loses the local price override
  (`.ravdo/data/telemetry_prices.local.json`); the restore command does not bring it back.
- In a clone that has unpacked a pinned ravdo, an `upgrade` of an older commit *to* v0.5.1 or earlier
  leaves new files out of its commit without a message. Delete the line `/.ravdo/*` from
  `.git/info/exclude` first; ravdo puts it back when it next unpacks a pin.
- An edit to an unpacked file in a pinned `.ravdo/` is lost when you check out a commit that tracks
  that file: git replaces ignored files without asking.

## FAQ

**`ravdo: command not found`.** Use `.ravdo/ravdo` from the project root, or `ravdo/framework/ravdo`
from the clone.

**`doctor` says npx is missing.** Install Node.js, or choose another board backend with
`init --board-backend`.

**`check` says `skip lint` / `skip test`, or `Checks passed; not configured: ...`.** Those jobs did
nothing. Either no command is set in `ravdo.toml [commands]`, or the preset's command found no tool:
the `skip` line says which. Set the command or add the tool; a project without one still passes.

**Can I use my own board, check runner or records store?** Yes, each is a plugin. See
`.ravdo/docs/process/plugins.md`.

**Is anything sent anywhere?** ravdo does not send your data anywhere by default. Worker telemetry
and handoffs stay in your project folder: git ignores `telemetry/` and `reports/`, so a clone on
another machine does not have them. A few commands do reach the network, for
example to look for a newer release or fetch the board tool; the
[vision](product/vision.md#non-goals) lists them. Your agents talk to their own providers as usual.
`check` also runs `.ravdo/ravdo scan`, which looks for secrets and personal data before they reach
the repo.
