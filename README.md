# ravdo

**Reusable Agent Verification & Development Orchestration.** A boilerplate for building software with
AI coding agents: a backlog where each task is the contract, decision and implementation records, one
`check` gate, a coordinator that delegates slices to Claude or Codex workers, human gates, and
lessons written down as they happen.

> Status: **pre-release (0.0.1)**. ravdo develops itself; the installer, upgrade command, process
> playbooks, telemetry and stack presets are on its own board (`.ravdo/ravdo ready`). The README
> quickstart is task DOC-001 and arrives with the first release.

Start with `docs/product/vision.md`, `AGENTS.md` and `docs/records/README.md`.

MIT licensed; see `LICENSE`.

## Developing ravdo

Use Python 3.11+ and install the pinned development tools in a virtual environment:

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
.ravdo/ravdo format
.ravdo/ravdo check --jobs 4
```

`format` uses Ruff's formatter; `lint` and the check gate run Ruff's E/F/W/I/B/UP rules.
To apply safe lint fixes, run `.ravdo/ravdo lint --fix`, then format again.
Ruff is a development dependency of this repository only. Consuming projects still need only
Python and choose their own lint and format commands. In self mode, `doctor` reports whether Ruff
is available as information; a missing development tool does not make doctor fail.

GitHub Actions runs the full check on Python 3.11–3.14. The configured test command is
`python3 -m unittest discover -s tests`; it includes the installation e2e tests. The check
also runs the privacy scan and the repository leak gate.

For the leak gate, put one Python regular expression per line in `leak-patterns.local.txt`.
Blank lines are ignored; use inline flags such as `(?i)` for case-insensitive matches.
The existing `*.local.*` ignore rule keeps this file local. Never commit it or its identifying
words. The gate scans tracked working files, staged content, paths, messages and historical content
across all refs, and withholds matching text from diagnostics. Missing patterns produce an explicit
skip (including in CI); invalid, empty or tracked patterns files fail the gate.
