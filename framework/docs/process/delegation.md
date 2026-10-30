# Delegation

How a coordinator splits work across parallel workers. Every number, tier and list below lives in
`ravdo.toml`; this page says how to use them, not what they are. Change the config, not the prose.

## When to delegate

Delegate a task when it is self-contained: clear acceptance criteria, files that do not overlap with
other running workers, and a check that can prove it. Do it yourself when it is a few lines, needs a
judgment call from the human, or touches a hotspot another worker is editing. Never run more
workers at once than `policy.max_workers`.

## Model and effort tiers

Pick a tier by the work, then look up the model in `models.tiers`:

- **cheap**: mechanical edits, doc fixes, renames, test scaffolding.
- **standard**: normal feature and bug work. The default.
- **strong**: design-heavy, cross-cutting or subtle work, and review of risky changes.

Only models in `models.allowed` may be used. Raising effort is a separate dial from the tier; keep it
at the default unless the task says otherwise.

## Ask first

Before spawning anything that matches an entry in `models.ask_first` (an effort level, or a tier and
size combination), stop and get the human's yes. Approval for one task does not carry to the next.
Also ask before anything outward-facing: pushing, publishing, adding remotes, deleting branches.
Pushing after integration happens only when `policy.push_after_integrate` is true.

## Approval table

When `policy.approval_table` is true, show the human a table before spawning and wait for a go:

| Task | Tier | Model | Effort | Ask-first hit? |
| ---- | ---- | ----- | ------ | -------------- |

One row per worker, models resolved from `models.tiers`. Skip the table only when the config turns it
off.

## Provider rules

- A usage limit is a pause, not a failure. When `policy.wait_on_limits` is true, wait for the limit
  to reset and resume the same worker on the same model.
- Never downgrade a model or switch providers silently to get past a limit or a slow queue. If the
  human wants a change, they say so.
- At most `policy.max_codex` Codex workers run at a time. Codex workers read `AGENTS.md` and follow
  the same contract; give them a task small enough to finish in one sitting, and expect to restate
  the rule to run project commands only through the wrapper.

## Workflow with Herdr

1. One worktree per task: `herdr` creates a worktree and branch (`feat/<prefix>-N-slug`) and a pane.
2. Render the contract from `worker-contract.md` with the task's values and send it as the first
   message to the worker in its pane.
3. Watch the panes. Answer questions; do not edit a worker's worktree while it runs.
4. When a worker reports done, read its handoff, run the full check yourself, then integrate (merge
   to the main branch, mark the task Done, commit the CIR draft from the handoff).
5. Close the pane and remove the worktree.

## Workflow without Herdr

Same steps with plain git: `git worktree add ../<prefix>-N-slug -b feat/<prefix>-N-slug`, start the
worker in that directory in its own terminal (or sequentially), paste the rendered contract, and
integrate from the main checkout when the handoff arrives. Parallelism is then your own terminals;
the `policy.max_workers` limit still applies.

## Integration

Contracts between workers (shared interfaces, file ownership) are written into the tasks before
spawning, not negotiated afterwards. Merge one worker at a time, run the full check after each, and
fix conflicts in the coordinator, not in the workers' branches.
