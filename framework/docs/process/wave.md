# Wave

Reading tier: coordinator.

A wave is one round of parallel work: pick, approve, claim, launch, watch, review, then
[integrate](integration.md). Durable state lives on the board, in records, handoffs and
telemetry, so a wave can resume after a context clear.

## 1. Pick

- `.ravdo/ravdo doctor`, then `.ravdo/ravdo ready`. Read each candidate with
  `.ravdo/ravdo backlog task <ID> --plain`. Skip `lane-human` tasks and anything waiting on
  a `needs-decision` label or a proposed record.
- Check the [gates](gates.md#when-a-gate-is-due) before choosing user-facing slices.
- Choose disjoint slices: no shared files, no two on one hotspot (`hotspots.files`), and
  at most `policy.max_workers` at once. Write shared interfaces into the tasks first.
- Sequence dependent slices into later waves instead of negotiating contracts mid-flight.

## 2. Approve

When `policy.approval_table` is true, show the human this table and wait for the go:

| Slice | Tier | Model | Effort | Reason |
| ----- | ---- | ----- | ------ | ------ |

Resolve models from `models.tiers`; flag any `models.ask_first` hit and get its own yes. Do not
spawn before the go, and do not carry one wave's approval to the next. See
[delegation](delegation.md) for tiers and provider rules.

## 3. Claim and launch

1. On the main branch: `.ravdo/ravdo backlog task edit <ID> -s "In Progress" -a @name`, with
   the model and effort in the task notes.
2. `.ravdo/ravdo worker launch <N> <slug> <kind> <model> <effort> "<refs>" "<notes>"`.
3. Arm the monitor with the line it prints (`.ravdo/ravdo worker watch ...`).
4. Tell the human in one line which workers run and on what.

## 4. Watch

Answer questions; never edit a running worker's worktree. A usage limit is a pause. React to
the monitor's BLOCKED, READY, dirty-worktree, idle and pane-gone events as in
[delegation](delegation.md#herdr-monitor).

## 5. Review and correct

On READY, read the handoff, the diff and the acceptance criteria; run `.ravdo/ravdo check`
yourself. If something is wrong, send the findings to the same worker with the exact failure.
The worker removes the old marker, adds a `Review fixes` section, re-checks, recommits and
restores one final marker; restart the monitor with the new commit count and `Review fixes`.
Count each round for the `corrections` telemetry signal. Two failed rounds on one point:
take the fix yourself or escalate the tier, and record it as `escalated_to`.

When the slice is sound, integrate it one at a time following [integration.md](integration.md).
