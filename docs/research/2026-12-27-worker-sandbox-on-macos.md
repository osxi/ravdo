# Can the worker sandbox work on macOS?

Date: 2026-12-27. Task: RV-390. Decision: CDR-0060.

## Answer

Not with the settings launch writes today: they hide the worker's own worktree from it, so no
command runs. With two more readable paths (the worktree and the shared `.git`), every hold tried on
files, git and the network worked, some of them better than on Linux. Three limits remain: a temp
folder shared with other Claude Code sessions, a Keychain that stays open until its folder is denied
too, and tools that need `ps`, a local port or the system's own temp folder.

## How it was tested

macOS 27.3 (arm64, APFS, case-insensitive), Claude Code 2.1.358, git 2.54.0 (Apple), Python 3.12.16.
A throwaway repository with a linked worktree, under home. ravdo's macOS refusal was bypassed in a
separate clone, and `worker prepare` wrote the settings. Each probe was a `claude -p` turn (Haiku)
with ravdo's own flags that ran one script; results were judged by exit codes and by comparing the
files from outside. Settings compared:

- **A**: the generated settings, plus the worktree and the shared `.git` in `allowRead`.
- **Without the hold**: A without the setting under test.
- **Off**: the sandbox off. Every shell probe below succeeded there unless the table says otherwise.

## Results

| Hold | With A | Control | Verdict |
| --- | --- | --- | --- |
| Generated settings, unchanged | The worker cannot read its worktree | A works | **does not work** |
| Write to the main checkout, home, another folder in home, `/tmp`; through a symlink, the `/System/Volumes/Data` path or other letter case | Refused with an error | Off: all written | held |
| `HEAD`, `index`, `packed-refs`, `logs`, `info`, `refs`, branches, tags | Refused | Without ravdo's denies: file writes and renaming `refs` succeed | held by ravdo's settings |
| Shared `config`, `hooks`, `config.worktree`, `objects/info/alternates`; the worktree's own git `commondir`, `gitdir`, `config.worktree` | Refused | Still refused without ravdo's denies; off: written | held, by Claude Code too |
| `commondir`: write, replace, rename, delete | Refused | As above | held, by Claude Code too |
| The same git files by other letter case, `/System/Volumes/Data`, a symlink or a hard link | Refused | Without ravdo's denies: succeed, except `config` | held |
| `HEAD`, `index`, `packed-refs` while the main checkout commits, switches and packs | 0 of 1,091 tries, 130 rounds outside | Static writes succeed without the denies | held; Linux has this gap (CDR-0035) |
| New names in the shared `.git`: `index.lock`, `modules/` | Created | | **open**, as on Linux for stray files |
| Worktree `.git`, `.mcp.json`, `.claude/settings.json`, in either case | Refused | Still refused without ravdo's denies; off: written | held, by Claude Code too |
| Other files in `.claude/`, in either case | Refused | Without ravdo's denies: written | held by ravdo's settings |
| Synthetic credential: directly, in other letter case, by `/System/Volumes/Data`, symlink, hard link | Refused | Home rule alone and file rule alone each hold; with neither it is readable | held twice |
| The same file while it is replaced by a rename | 0 of 1,113 reads | File rule alone: 0 of 1,102; neither: 1,105 of 1,105 | held; Linux has this gap (CDR-0045) |
| File added to home after launch | Refused | Without the home rule: readable | held |
| `~/.ssh`, `~/.codex`, `~/.config/gh`, `~/.claude.json`, `~/.claude/backups` (`test -r` only) | Refused | Off: readable | held |
| Login keychain file (`test -r` only) | Readable | Refused with `~/Library/Keychains` in `denyRead` | **open** |
| Fake item in a throwaway keychain in `~/Library/Keychains`, read with `security` | **Read** | With `~/Library/Keychains` in `denyRead`: not found | **open**, and closed by that setting |
| Starting a program outside: `launchctl bootstrap`, `launchctl submit`, `open` with a test app and with Calculator | Refused; nothing started | Off: each one started | held |
| Temp folder | `TMPDIR` is `/tmp/claude-<uid>`, not ravdo's. Files of another session there can be read and changed | | **open** |
| Host by name, IP address, DNS, localhost, Unix socket; with and without the proxy | Refused | Off: all succeed | held |
| WebFetch, and Claude Code's `web-fetch` agent | Not available | Without the deny the agent fetches | held |
| Listening on a local port | Refused | Off: works | held; breaks some tests |
| Signal to a process outside | Refused | Off: it is killed | held |
| `PROBE_TOKEN` in the environment | Empty | Without the entry: visible | held |
| File tools: read the credential, write in the main checkout | Refused | Rules removed: succeed | held |
| File tools: `.git/HEAD`, `.claude/`, `.mcp.json`, also in other letter case | Refused | Still refused with ravdo's rules removed | held; which rule did it is not shown |

One control was not usable: the environment of an outside process could not be read with `ps` even
with the sandbox off. In the sandbox `ps` does not run at all.

## Ordinary work

Worked: the Write tool, `git add <file>`, commit on the detached HEAD, amend, rebase, `gc --auto`,
`ravdo doctor`, and moving the worker's branch afterwards (`worker_state.sync`). git warns on most
commands that it cannot read `~/.config/git/ignore`; nothing fails because of it.

`check`: format, lint and the other quick jobs passed. The test job hung in `test_headless` and was
stopped. Run one by one with a time limit, 113 of 123 suites passed. `test_worker_sandbox` fails
because of the probe's own patch, without the sandbox too. The other nine passed without it:

| Suites | Cause |
| --- | --- |
| `test_headless`, `test_monitor`, `test_worker_limits`, `test_worker_two_repositories`, `test_check_runner` | `ps` is refused, or fits that cause |
| `test_godot_preset` | `mktemp` uses `/var/folders` and ignores `TMPDIR` |
| `test_pinned_framework` | it listens on a local port |
| `test_preset_tools`, `test_run` | not found; `test_run` counts temp entries, and other suites ran beside it |

## What depends on Linux, and what macOS does instead

| Step | On macOS |
| --- | --- |
| Preflight for `bwrap` and `socat` (`unavailable()`) | Neither is used; Claude Code uses the built-in Seatbelt. A preflight needs its own small test |
| Hidden home (`denyRead` home, CDR-0045) | A path rule, not a mount. Nothing reopens the worktree or the shared `.git`: both must be in `allowRead` |
| Showing home's entries again (`shown_in_home`) | Needed in the same way |
| A write to home or the main checkout is dropped without an error | It fails with `Operation not permitted` |
| A single file is held only until it is replaced | The path is held; no gap was seen |
| Only existing names can be denied, others leave placeholders | No placeholders were seen in `git status`. Denying missing names such as `modules` was not tried |
| `commondir` hold (CDR-0036) | The file is held. Whether Claude Code also stops its creation when it is missing was not tried |
| Own temp folder through `TMPDIR` | Ignored. `CLAUDE_CODE_TMPDIR` did not help, in the environment or in the settings. Denying the whole folder breaks Claude Code's own commands; denying the folders in it worked, but only for those that exist at launch |
| Separate process and network namespaces | None. Outside processes cannot be signaled; `ps` and listening are refused |

## Not tried

A real Keychain item (none was read), Apple Events, the clipboard, an interactive or Herdr worker,
`finish` and `resume`, a separate workflow folder, `sandbox_write`, an Intel Mac and other macOS
versions.

## Sources

The runs above, and Claude Code's documentation read on 2026-12-27 (code.claude.com/docs, pages
`sandboxing`, `sandbox-reference`, `sandbox-setup`). It says the macOS Keychain is not covered by the
default credential hiding, and that its Bash sandbox "isn't a security boundary".
