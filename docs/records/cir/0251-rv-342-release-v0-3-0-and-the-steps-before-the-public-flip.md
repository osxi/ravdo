---
id: doc-cir-251
title: 'CIR-0251: RV-342: release v0.3.0 and the steps before the public flip'
type: other
created_date: '2026-12-23'
---

# CIR-0251: RV-342: release v0.3.0 and the steps before the public flip

Status: released 2026-12-23, the flip is open · Tasks: RV-342 (RV-229 folded in) · Decisions: none · Commits: f599f7a, tag v0.3.0

**Scope / outcome.** v0.3.0 is tagged at f599f7a and released on GitHub. The repository is still private; making it public is the human's step.

**Changes.** VERSION, CHANGELOG (a `0.3.0` section with a short summary), config shape snapshot, managed blocks, the pin example in `docs/guide.md`, and a "Releasing" procedure in `CONTRIBUTING.md` that puts the tag before any further merge.

**Verification.** `check --full` `All checks passed. (204s)`. Hosted CI run 51340924974 passed on f599f7a (Linux 3.11 and 3.14, macOS 3.14, `check`). From clones: a new install and an upgrade from v0.2.0, with and without `--to v0.3.0`; `doctor` clean each time.

**What going public exposes.** Checked 2026-12-23:
- History: gitleaks 8.30.1 over 868 commits, no leaks. The project's private patterns over every diff, path, commit message and tag: no hits. Emails are all GitHub noreply.
- The maintainer's first name is on every commit and on the release tags, as author, committer or tagger. The scan above does not read those fields. The human chose to keep the full history.
- CI logs become public with the repository. The logs of 345 of 346 runs hold no tokens, emails, home paths or private patterns. They do name the two self-hosted runners and their container ids.
- No secrets, artifacts or caches in Actions. Three open pull requests, all from Dependabot, are not in the history scan.

**Human steps, in this order.**
1. Unregister both self-hosted runners, `4u-runner-01` and `4u-runner-02`. This must come first: on a public repository a fork's pull request could target them.
2. Delete the `CI_RUNNER` variable; nothing reads it now.
3. Make the repository public.
4. Right after, because GitHub does not offer these on this private repository: protect `main` and require the check named `check`, with administrator bypass left on (the coordinator pushes to `main` directly, and a push that changes only `backlog/` or `docs/` never gets a check); turn on private vulnerability reporting, which `SECURITY.md` promises; require approval before workflows run for outside contributors.

**Follow-ups** (task ids). RV-343 (OS sandbox) is next after the flip.
