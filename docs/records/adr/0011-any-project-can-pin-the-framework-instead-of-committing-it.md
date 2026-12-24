---
id: decision-adr-11
title: 'ADR-0011: Any project can pin the framework instead of committing it'
date: '2026-12-24'
status: accepted
---

# ADR-0011: Any project can pin the framework instead of committing it

Status: accepted

**Context.** Almost all that ravdo adds to a repository is the committed framework. A new install of
v0.5.0 tracks 197 files, 182 of them in `.ravdo/`; one project's upgrade to v0.5.0 changed 91 files.
ADR-0009 already has a launcher that fetches a release by version and checksum, but offers it only with a
separate workflow repository. A spike on 2026-12-24 pinned projects whose board, records and
`ravdo.toml` stay in place: a new install then tracks 18 files, and an upgrade changed 4.

**Decision.** This supersedes ADR-0002.

1. Any project may *pin* the framework: git tracks a launcher, the pin and an ignore file in
   `.ravdo/`, and the launcher unpacks the release into the ignored rest (ADR-0009 point 8, CDR-0046).
2. The *committed* framework stays fully supported, with `lock.json` and `upgrade` as in ADR-0002.
3. New installs are pinned by default once `check` has passed in a pinned project on hosted CI (Linux
   and macOS) and in a cloud agent sandbox. Until then they are committed. `--framework committed`
   always gives a committed one.
4. When neither the cache nor the source has the version, `init` refuses and names
   `--framework committed`.
5. Existing projects change only through `ravdo framework pin`, and go back with `ravdo framework
   commit`. `upgrade` names the command and never switches.
6. `workflow internal` keeps the pin.
7. ravdo's own repository stays in self mode (ADR-0004).

What ADR-0002 asked for:

- **Offline use.** After the first run of a version on a machine, the cache serves it without a network.
  A machine that must work offline from a fresh clone uses the committed framework.
- **Worktrees.** They unpack from the same cache; `worker launch` does so before the sandbox starts.
- **CI.** It fetches the release from its source, or keeps the cache between runs.
- **Upgrades** remain ordinary commits that can be reverted.

**Alternatives.** Only ever an option: most projects would keep the large commit. Leaving out unused
presets: saves about 11 percent of the bytes in the measured project. One archive in the repository: adds about 0.3 MB
to history at every release and cannot be reviewed. Both keep a fresh clone working offline.

**Consequences.** The first command for a version on a machine needs the source; without it, it fails
with a message. Every pinned project depends on the source keeping its release tags. A review sees a
version and a checksum, not the framework's code. Existing history does not shrink, and each worktree
still holds the unpacked files. Scripts that call a path in `.ravdo/` run a ravdo command first.

**Links.** ADR-0002, ADR-0004, ADR-0009, CDR-0046, RV-395 to RV-400
**Acceptance.** Accepted by the human on 2026-12-24 in the coordinator session (interactive decision):
option first and then the default, with points 4 to 6.
