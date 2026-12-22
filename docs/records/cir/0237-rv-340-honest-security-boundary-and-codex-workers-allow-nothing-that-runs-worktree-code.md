---
id: doc-cir-237
title: 'CIR-0237: RV-340: honest security boundary, and Codex workers allow nothing that runs worktree code'
type: other
created_date: '2026-12-22'
---

# CIR-0237: RV-340: honest security boundary, and Codex workers allow nothing that runs worktree code

Worker: claude sonnet high. Status: done · Tasks: RV-340, RV-330 · Decisions: CDR-0021 read; candidate below · Commits: see the branch.

**Scope / outcome.** `SECURITY.md` states the threat model and that no OS boundary is enforced until S1 (RV-343). The shipped Codex rules forbid only; nothing runs outside the Codex sandbox, so tests, hooks and `changelog accept` run sandboxed. Codex workers leave changes uncommitted; the coordinator reads the diff and commits. `delegation.md` gains the "Outside diffs" gate and a human gate before pushing contributed work. RV-330 is answered: a line no rule splits runs in the sandbox by design.

**Changes.** Rules file, `CODEX_EXTRAS`, tests, `SECURITY.md`, delegation, worker-approvals, worker-contract, worker README, parity checklist, CHANGELOG.

**Verification.** `test --full test_worker` OK; `check --jobs 4`: `All checks passed. (572s)`. Live Codex `execpolicy check` decisions; no live sandboxed worker run.

**Discoveries and limits.** An allow or prompt rule moves a command out of the Codex sandbox, and it is the sandbox that refuses the network and the git directory. A rules file that allows nothing is stricter than the previous one and makes the unsplit-script gap (RV-310) harmless. Existing workers keep their copied rules.

**Follow-ups.** Done-signal for a dirty Codex worktree; live sandbox smoke; optional coordinator commit helper.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (6f67037): `check --full` passed, pushed, hosted CI passed. Worker claude
sonnet high, first pass. The machine was rebooted before this record was written; it was closed out on
2026-12-22 from the handoff and the board.

CDR candidate (Codex rules forbid only; the coordinator commits): dismissed as a separate record. The
human decided it in the batch 13 approval, and it only tightens what a Codex worker may do. It retires
the Codex `--no-verify` prompt rule that CDR-0021 mentions (RV-303), because Codex no longer commits.

Follow-ups filed: PRC-160 (done signal for a dirty Codex worktree) and PRC-161 (live sandbox smoke),
both m-11. The optional `worker commit-codex` helper was not filed: Codex is paused, and plain
`git -C <worktree>` commands cover it. RV-330 is closed as answered here. Not verified: a live Codex
worker under the new rules (PRC-161).
