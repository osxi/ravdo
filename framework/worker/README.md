# Worker folder trust

`ravdo worker launch` never answers an agent's folder-trust prompt. Installing ravdo
or copying worker permission files does not grant agent trust. Trust is granted by
the human in the agent's own interactive folder-trust dialog, after reviewing the
project and the exact worktree. This applies to Claude and Codex.

If Herdr reports `agent_not_ready` at startup or contract submission, launch stops
without sending keys and closes only the newly created worker pane. The error
reports the retained checkout path. If pane cleanup fails, it also reports the
exact pane-close command to run.

After the contract is accepted, launch confirms the agent left idle and presses Enter once if
the contract sat unsent; it never sends a key to a blocked agent. If the agent stays idle it
reports `agent_not_ready` and leaves the pane open for you.

Open that checkout in a Herdr pane and run the chosen agent (`claude` or `codex`)
with the launch's model and effort flags. Review the trust dialog and select its
affirmative option only if you trust those files. The launcher has not delivered a
contract successfully: once the agent waits for input, `ravdo worker resume` (the
launch's arguments without the slug) sends it and claims the task; see
`docs/process/delegation.md`. The branch and checkout remain, so do not repeat
`worker launch` with the same slug. A new worktree may need its own manual trust
approval, depending on the agent's trust scope.

A startup update prompt is reported separately from folder trust. Launch sends no
keys and leaves that pane open: answer it there, then run `ravdo worker resume`.

Ravdo has no install-time human-trust record, so it does not infer permission to
select Yes from project configuration, repository identity, or permission files.

## Codex changelog approval

The shipped Codex worker rules prompt before `.ravdo/ravdo changelog` and
`./.ravdo/ravdo changelog`, including `accept <version>` with or without `--file`.
This prompt overrides the broad `.ravdo/ravdo` allow rule because accepting a
released changelog correction requires review. Ordinary ravdo commands remain
allowed. `worker launch` copies these rules into each new Codex worktree; existing
workers keep their copied rules. Installed projects receive the rules through
`upgrade` after a release.
