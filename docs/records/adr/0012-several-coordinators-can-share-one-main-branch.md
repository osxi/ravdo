---
id: decision-adr-12
title: 'ADR-0012: Several coordinators can share one main branch'
date: '2026-12-26'
status: accepted
---

# ADR-0012: Several coordinators can share one main branch

Status: accepted

**Context.** ravdo assumes one coordinator per project. `worker finish` pushes without fetching, a
claim is a local commit made after the worker started, and the next task, roadmap or record id is
the highest one on disk plus one. With a second clone the push is refused after the worktree is
gone, two machines can build one task, and two tasks can get one id: git merges those without a
conflict, because the file names contain the titles, and Backlog.md then refuses the id. The human
decided on 2026-12-26 to support this as an opt-in, in both layouts (RV-401).

**Decision.**

1. **The key.** `[policy] shared_main = true`, default false. With false, launch and finish make the
   git calls they made before. With true, launch, resume, finish and commit refuse, in one line,
   on the bundled `sqlite` board (one binary file, which git cannot merge), when
   `push_after_integrate` is not true, and when the base branch has no upstream. `doctor` says the same.
2. **The remote decides.** Whoever pushes first owns the claim or the id. Nothing is force-pushed and
   no pushed commit or id is changed.
3. **Shared commits are built aside.** They are made in a temporary worktree (CDR-0049) that holds the
   fetched remote branch merged with the local one, pushed from there as
   `<commit>:refs/heads/<base>`, and only then does the local branch move, as a fast-forward. A
   refused push means: fetch, build again, push again. The person's checkout never holds a merge
   that did not land.
4. **Finish** fetches first and stops there when the remote cannot be reached. Then: merge remote,
   local and slice; renumber; full check; push; move the local branch; close the worker out; commit
   the board and push that the same way. A move of the remote or local branch during the check is
   judged as in CDR-0049: only board and records files need the quick steps, anything else a full
   check. After three full checks in one run it stops with nothing landed. The push comes before the
   close-out, so a refused one never finds the worktree gone. The record of an unfinished close-out
   (ADR-0009) is kept in both layouts, so running finish again pushes a board commit that is left.
5. **Launch** syncs, refuses a task that is then In Progress and names the commit that claimed it,
   makes and pushes the claim, and only then starts the worker. It stops when unpushed local commits
   touch more than board and records files, since those have not passed a check here. The clone that
   claimed a task notes that in its own ignored state, and `worker resume` goes by that note. When the
   start fails the claim stays: launch prints the resume command, and the board command plus
   `worker commit` that release it. `worker commit` syncs and pushes.
6. **Ids.** A clash is an id on the fetched branch that an unpushed task or record also has. The unpushed
   one gets the next free number. The clone could not know the pushed one, so an id in a line that
   its unpushed work added means its own; those lines are rewritten. A line both sides changed
   is a merge conflict or is listed for a person, never guessed. The renumbering is a commit of its own with one
   `Renumbered: <old> -> <new>` line per id, so that a worker's branch forked before it can be
   corrected when it is merged. A task with a worker never changes: its id was pushed with the claim.
7. **Seams.** Renumbering is an optional verb `renumber <old> <new>` of the board and of the records
   store, which changes the item itself (file name, id, title, heading, dependencies on it). Core finds
   the clash, picks the number and rewrites the other references. Without the verb a clash stops the
   command and is named. Backlog.md, flat-files and markdown-files get it.
8. **Separate workflow repository.** The code goes first, by the steps of point 4, then the workflow
   repository, which has the claims, ids and renumbering. No id reaches the code repository.

**Alternatives.**

- Documenting rules for two people instead: rejected by the human.
- Ids with a clone's own prefix or number range: no clash to repair, but every id changes shape, and
  Backlog.md picks its own.
- `backlog doctor --fix`: does not know which copy was pushed, and only reports text references.
- `git pull --rebase` in the main checkout: rewrites local commits, and a conflict lands on the
  person's checkout.

**Consequences.** A slice needs two pushes, the second one for the board only. Merging stays the
bottleneck: each landing that meets new code needs another full check. Worker limits stay per
machine and telemetry is not shared. Commit messages keep an old id.

**Links.** RV-401, RV-409 to RV-415, CDR-0049, ADR-0009, ADR-0010, CDR-0057
**Acceptance.** Accepted under the approval the human gave for the batch on 2026-12-26: records that
follow their answers (opt-in key, both layouts, the second push renumbers, the two refusals) land as
accepted. The human confirmed it later that day from the
coordinator's summary of the design.
