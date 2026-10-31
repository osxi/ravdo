# Integration

Reading tier: coordinator.

Integrate one slice at a time from the main checkout, after [wave](wave.md) review. Never fix
conflicts inside a worker's branch.

## Order

1. Untrack anything a worker force-added under `reports/` (`git rm --cached`).
2. Review the handoff, including [decision candidates](#decision-review).
3. `git merge --no-ff feat/<branch>`.
4. Before anything else run `git diff --name-only --diff-filter=U`; a conflict marker was once
   committed. Backlog-only conflicts keep main's side; resolve code conflicts in the
   coordinator and `git grep -n '^<<<<<<<\|^>>>>>>>'` before continuing.
5. `.ravdo/ravdo format`, then `.ravdo/ravdo check --full`. Read the result line; never chain
   `check | tail && git commit`.
6. Record outcomes: `.ravdo/ravdo telemetry outcome <ID> <signal> <value>` for `check_full`,
   `corrections`, `accepted` (`first_pass`, `after_rework` or `rejected`), `escalated_to`
   (when you escalated) and `regression` (if a later slice finds one).
7. Confirm a user can reach the work from a fresh start before marking Done. If not, file a
   follow-up and say so in the CIR.
8. Check off the criteria and the Definition of Done items, set the Final Summary to the CIR link
   (step 9), and mark the task Done.
9. Write the CIR (`.ravdo/ravdo records new cir "Title"`) from the handoff's draft, the
   integration notes, the model and effort, and what was not verified.
10. File follow-ups, each with an acceptance criterion and a milestone (`-m m-N`). Apply
    `gates.debt_label` when "Not verified" names something a human must judge.
11. Exit the worker (the agent writes its cost totals only on exit), then run
    `.ravdo/ravdo telemetry harvest <ID>`. Command-run data is lost with the worktree, so
    harvest first.
12. Remove the worktree, branch and workspace; commit the board and records changes.
13. Push only per `policy.push_after_integrate` (default false: stop and let the human push).
    When pushed, read the CI run for that commit before the next merge.

## Decision review

Before accepting a worker's slice, review its handoff's **CDR candidates** section, including
an explicit “None”. For each candidate, record a disposition and reason in the task's
integration notes and the CIR's coordinator integration notes:

1. **Promote** a consequential choice: draft a proposed ADR or CDR with
   `.ravdo/ravdo records new <adr|cdr> "Title"`, carry over rationale and evidence, and link
   the record, candidate and task. Keep it proposed until the human accepts it through the
   [decision flow](decisions.md#proposed-to-accepted).
2. **Dismiss** with a reason, such as an existing accepted record already covering the choice
   (link it), or the choice being a routine implementation detail. Do not silently drop a
   candidate or claim dismissal is human acceptance.
3. For a promoted record, present the proposal to the human. Record acceptance or rejection
   in the record and task; at acceptance file follow-up tasks with criteria and milestones.
   Keep dependent work waiting while the proposal is unresolved. A proposed record waiting
   on the human is a [fork gate](gates.md#when-a-gate-is-due).
4. Run `.ravdo/ravdo records sync`, `.ravdo/ravdo records check` and `.ravdo/ravdo ready` to
   refresh the index, tracker links and pending-decision view. Record remaining human decisions
   explicitly in the integration notes.

## Smoke run

`ravdo smoke` runs `[commands] smoke`: a short real run that catches startup, teardown,
window or network failures that unit tests miss. It is a passthrough like `run` and `shot`,
and it fails with a clear message when no command is configured. Presets (PRE-*) supply the
real command; `ravdo doctor` reports whether one is set.

- Run it before a release and after risky integrations, by hand or from the coordinator.
- Never add it to `[check] jobs` or `[check.extra]`: `check` stays fast and deterministic, and
  it is the only definition of green.
- Keep it bounded: the command sets its own timeout (`ravdo smoke` adds none) and exits
  nonzero on any error or crash.
- Use disposable data only: a temporary directory or a seeded fixture, never real saves,
  session data or a user's home folder.
- The release playbook is still to come: the release task (RV-26) cites this section, and its
  follow-up adds the release trigger.
