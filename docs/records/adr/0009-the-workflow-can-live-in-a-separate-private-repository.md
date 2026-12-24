---
id: decision-adr-9
title: 'ADR-0009: The workflow can live in a separate private repository'
date: '2026-12-23'
status: accepted
---

# ADR-0009: The workflow can live in a separate private repository

Status: accepted

**Context.** The board, records, process docs, configuration and the framework sit in the project's own
repository, so everyone who can read the code can read how it is made (RV-368). On 2026-12-23 the
human decided: an option moves them out, in two steps (a private repository for the workflow, then
ravdo fetched by version and checksum), and the code repository may show only small neutral stubs,
not `ravdo.toml`. The default stays as it is, and so does ravdo's own repository: it keeps its board,
records and configuration in place (self mode, ADR-0004), and the option is tested in scratch projects.

**Decision.** With the option on, a project is two repositories: the *code* and the *workflow*.

1. **What moves.** The board, `docs/records/`, the charter, lessons, vision and project process docs,
   telemetry, `ravdo.toml`, project plugins and all of the project's agent instructions.
2. **What stays.** `AGENTS.md` and `CLAUDE.md` as fixed stubs that say to run
   `.ravdo/ravdo instructions` and follow it; and in `.ravdo/` a launcher, a pin (version and
   checksum) and an ignore file. They name ravdo, and nothing else about the workflow. Until step two
   lands, the whole `.ravdo/` stays committed.
3. **The link is local.** The workflow repository is cloned outside the code checkout. Its path is in
   the code repository's local git config (`ravdo.workflow`), which every worktree shares and git
   never pushes; CI sets `RAVDO_WORKFLOW`. No tracked file names it. A missing link is an error that
   says how to set it, never a fallback to files in the code repository.
4. **Two roots in the program.** Config gets a workflow root beside the project root; with the option
   off they are the same folder. Board, records and telemetry adapters get the workflow root as
   `RAVDO_ROOT`, so existing adapters work, and a new `RAVDO_CODE_ROOT`. Commands, checks, worktrees and
   `reports/` keep the code root.
5. **Workers read, the coordinator writes.** A worker has a worktree of the code only. The sandbox
   already lets it read the rest of the disk and write none of it. The coordinator commits the board
   and records to the workflow repository, and each closed task names the code commit it shipped in.
6. **Finish.** Merge, check and push the code first, then commit and push the workflow. Each step can
   be run again; a stop between them leaves a board that is behind, never one that is ahead.
7. **Git text.** Task branches stay local. Merge and worker commit messages leave out task ids and
   branch names; agent attribution lines stay. `check` fails on a workflow file that is tracked, staged or not ignored
   in the code repository, on a changed stub, and on a task id in a commit not yet pushed. Ignore
   lines go to `.git/info/exclude`.
8. **The fetched framework.** The launcher downloads the pinned version once into a cache for the user,
   verifies the checksum and unpacks it into the ignored part of `.ravdo/`, so paths such as
   `.ravdo/docs/` and `.ravdo/presets/` work in every worktree. `worker launch` unpacks from the cache,
   since a worker has no network. A mismatch refuses to run. The source defaults to the public
   releases; a mirror or private repository is set in local git config or the environment and uses the
   existing Git login. `upgrade` changes the pin.
9. **Switching.** `ravdo workflow external <path>` and `ravdo workflow internal` move the files and
   commit in both repositories. Both refuse a dirty checkout or a live worker, and warn that Git
   history keeps the old copies. ravdo never rewrites history.

**Update 2026-12-23 (RV-373, accepted by the human).** Point 7: the code repository's tracked
`.gitignore` keeps ravdo's block without the lines that name the board, records and telemetry, so
every clone and CI still ignore `reports/` and `.env`. The full list goes to `.git/info/exclude`.

**Update 2026-12-23 (RV-368, accepted by the human).** Point 2: two more files stay in the code
repository, `CREDITS.md` (third-party licenses) and ravdo's block in `.gitattributes` (changelog
merges). Neither names a tool, a setting or the workflow repository. The comment in that block hints
at parallel work and gets neutral wording (CORE-107).

**Alternatives.**

- A git submodule: `.gitmodules` publishes the private address.
- An ignored clone inside the code checkout: worktrees do not get it, and `git add -f` or `git clean`
  can reach it.
- A separate branch: whoever reads the code reads it too.
- Nothing tracked at all: CI could not run ravdo, and agents would find no instructions.
- `ravdo.toml` in the code repository: simpler, but shows models, policy and limits.

**Consequences.**

- **Without access to the workflow repository, `ravdo check` cannot run**, because `ravdo.toml` holds
  the commands. It fails with a clear message. CI needs a read-only key; an outside contributor, and
  CI on a fork, run the project's own test command.
- The stubs still show that ravdo is used. Commit times, sizes and authors are not hidden.
- Two pushes replace one, so a finish can stop halfway (point 6).
- For projects with the option on, step two replaces ADR-0002's committed framework; ADR-0002 stays
  the rule for all others.
- Work follows in four slices: the two roots and stores; the wave across two repositories; the stubs,
  guard, `init`, switching and guide; the launcher, cache and pin.

**Links.** RV-368, ADR-0002, ADR-0004, ADR-0006, ADR-0007, ADR-0008
**Acceptance.** Accepted by the human on 2026-12-23 in the coordinator session (interactive decision),
after being told that a clone without access to the workflow repository cannot run `ravdo check`. One
change at acceptance: agent attribution lines stay in commit messages. Recorded on RV-368.
