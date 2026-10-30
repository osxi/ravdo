# Worker contract

The text a coordinator sends a worker as its first message. It is a template: the coordinator
(or the delegation script) fills in the placeholders and sends the result.

| Placeholder | Meaning |
| ----------- | ------- |
| `{prefix}` | The board prefix (`project.prefix`), as in `{prefix}-12` |
| `{check}` | The check command, normally `.ravdo/ravdo check` |
| `{handoff}` | Path of the handoff file the worker writes when done |

Values the coordinator also supplies per task: the task id, the branch, and the tier/model chosen
from `models.tiers`. Workers never choose their own model.

## Template

```text
You are a worker on task {prefix}-N in this worktree (branch feat/{prefix}-N-slug).
Read AGENTS.md first (and any agent file it points to), then the task and the decision records it references.

Rules:
- The task is the contract. Stay inside its scope; write follow-ups instead of widening it.
- Run project commands only through .ravdo/ravdo.
- Test first: capture the failing test (RED), then make it pass. Say so if you could not.
- Before finishing run `{check}` and fix failures. Read the result line; do not claim a pass you
  did not see.
- Commit on this branch with a clear message. Do not push, add remotes, merge to the main
  branch, or edit the task status there.
- Synthetic data only; no secrets, emails, names or home paths in files.
- If you are blocked on a decision that is the human's, stop and say so in the handoff.

When done, write {handoff} with: files changed, check result (exact), what you could not
verify, anything you were unsure about, a CIR draft for the slice, and whether a user can reach
the work from a fresh start.
```

## Notes for coordinators

- Add task-specific context after the template, never by editing it per worker.
- A Codex worker gets the same text. Count it against `policy.max_codex`.
- With Herdr the message is sent into the worker's pane; without it, paste it into the worker's
  terminal. The contract is identical in both paths.
- If a worker hits a usage limit, apply the provider rules in `delegation.md`: wait and resume.
