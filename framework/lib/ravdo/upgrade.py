"""`ravdo upgrade [--check] [--to vX] [--from path|url] [--force]`: move an installed project to a
newer framework version (INS-003).

The project's own `.ravdo/` only finds the target release (a local checkout as it is, or a tag
shallow-cloned from a git url) and hands over to that release's `framework/ravdo upgrade`, run in
the project. So the templates, VERSION, migrations and changelog all come from one tree, the way
`init` runs from a checkout. The target compares the managed files with the lock hashes, replaces
`.ravdo/`, refreshes the managed blocks, runs the migrations, rewrites the lock and commits. An
upgrade that fails or ends by Ctrl-C, SIGTERM or SIGHUP restores no tracked file: before the commit
it prints the command that does, after it the commit is kept and the index repair is named.
"""

import argparse
import contextlib
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import (
    blocks,
    changelog,
    config,
    init,
    install,
    lock,
    migrations,
    modules,
    pinned,
    record_links,
    versions,
    worker_linked,
)

Refused = install.Refused
STOPPED = (
    "An earlier upgrade stopped before its commit and the tree may be partly upgraded. It was "
    "clean before"
)
STARTED = "ravdo-upgrade-started"  # in the git directory; see note_started
PRICE_SEED = ".ravdo/data/telemetry_prices.json"


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="ravdo upgrade", description="Upgrade the installed ravdo.")
    p.add_argument("--check", action="store_true", help="report the available version only")
    p.add_argument("--to", help="release tag to fetch, e.g. v0.2.0 (default: the newest tag)")
    p.add_argument(
        "--from", dest="source", help="a ravdo checkout or a git url (default: the lock's source)"
    )
    p.add_argument("--force", action="store_true", help="replace managed files edited locally")
    p.add_argument(
        "--sync-agents",
        action="store_true",
        help="re-sync the agent files with [project] agents at the installed version",
    )
    p.add_argument("--label", help=argparse.SUPPRESS)  # the lock's source, set by the hand-over
    return p.parse_args(argv)


def main(cfg: config.Config, argv: list[str]) -> int:
    args = parse(argv)
    if cfg.is_self:
        print("ravdo: self-hosted: nothing to upgrade")
        return 0
    try:
        if is_target(cfg) and not args.source and not args.to:
            return apply(cfg, args)
        return hand_over(cfg, args)
    except Refused as err:
        print(f"ravdo: {err}", file=sys.stderr)
        return 1


def is_target(cfg: config.Config) -> bool:
    """True when this code is a ravdo checkout, not the project's installed .ravdo/."""
    return init.FRAMEWORK != (cfg.root / ".ravdo").resolve()


def is_release(version: str) -> bool:
    try:
        versions.parse(version)
    except ValueError:
        return False
    return True


def read_lock(root: Path) -> dict:
    try:
        data = json.loads((root / lock.PATH).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise Refused(f"cannot read {lock.PATH}: {err}{stopped_note(root)}") from None
    if not isinstance(data, dict) or not is_release(str(data.get("version", ""))):
        raise Refused(f"{lock.PATH} has no valid version")
    return data


def installed(root: Path) -> dict:
    """What is installed, as the lock has it: `version`, `source` and `files`. A pinned framework
    (pinned.py) has its version in the pin and its source in this clone's settings."""
    if not pinned.is_pinned(root):
        return read_lock(root)
    return {"version": pinned.read(root)["version"], "source": pinned.source(root), "files": {}}


# --- the installed side: find the release and hand over ---


def hand_over(cfg: config.Config, args: argparse.Namespace) -> int:
    source = args.source or installed(cfg.root).get("source", lock.LOCAL)
    if source == lock.LOCAL:
        raise Refused(
            "this install came from a local checkout; pass --from <checkout or git url> [--to vX]"
        )
    with tempfile.TemporaryDirectory(prefix="ravdo-upgrade-") as tmp:
        tag = args.to
        if not tag and not args.source and pinned.is_pinned(cfg.root):  # a folder as well
            tag = newest_tag(source, Path(tmp))
        src, label = fetch(source, tag, Path(tmp))
        entry = src / "framework" / "ravdo"
        if not entry.is_file() or not (src / "framework" / "VERSION").is_file():
            raise Refused(f"{source} is not a ravdo release (no framework/ravdo and VERSION)")
        flags = [
            f
            for f, on in (
                ("--check", args.check),
                ("--force", args.force),
                ("--sync-agents", args.sync_agents),
            )
            if on
        ]
        cmd = [sys.executable, str(entry), "upgrade", "--label", label, *flags]
        # No bytecode in the release (it would mark its commit -dirty in the lock). The target
        # replaces this .ravdo/, so nothing here may run after it returns, or be loaded.
        modules.load_all()
        env = {
            **os.environ,
            "PYTHONDONTWRITEBYTECODE": "1",
            "RAVDO_UPGRADE_NEXT_COMMAND": next_command(args, source),
        }
        return run_target(cmd, cfg.root, env)


def run_target(cmd: list[str], root: Path, env: dict) -> int:
    """Run the target release's upgrade and wait for it, interrupted or not: it has to say what it
    left, and subprocess.call would SIGKILL it on Ctrl-C."""
    with subprocess.Popen(cmd, cwd=root, env=env) as target, signals_passed_to(target):
        code = target.wait()
    return code if code >= 0 else 128 - code  # killed by a signal: the shell's exit status


@contextlib.contextmanager
def signals_passed_to(child: subprocess.Popen):
    """Inside, SIGTERM and SIGHUP are passed on to `child`, and Ctrl-C does nothing here: the
    terminal sends it to the child too, and a second one could cut its report short. Entered after
    the child started, so it inherits none of this. A signal the caller ignores (nohup) or handles
    is left alone."""

    def forward(signum, _frame):
        child.send_signal(signum)

    def wait_on(_signum, _frame):
        pass

    previous = {}
    try:
        for name, handler in (("SIGINT", wait_on), ("SIGTERM", forward), ("SIGHUP", forward)):
            signum = getattr(signal, name, None)  # no SIGHUP on Windows
            untouched = (signal.SIG_DFL, signal.default_int_handler)
            if signum is not None and signal.getsignal(signum) in untouched:
                previous[signum] = signal.signal(signum, handler)
        yield
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def fetch(source: str, tag: str | None, tmp: Path) -> tuple[Path, str]:
    """(release checkout, the source the lock records). A directory without --to is used as it
    is; otherwise the tag (default: the newest vX.Y.Z) is shallow-cloned into tmp."""
    path = Path(source).expanduser()
    local = path.is_dir()
    if local and not tag:
        return path.resolve(), lock.LOCAL
    url = path.resolve().as_uri() if local else source
    if not tag:
        tag = newest_tag(url, tmp)
    tag = tag if tag.startswith("v") else "v" + tag
    try:
        install.git(tmp, "clone", "-q", "--depth", "1", "--branch", tag, url, "release")
    except Refused:
        # Diagnose a missing tag without hiding other clone failures (network, permissions).
        found = install.git(tmp, "ls-remote", "--tags", "--refs", url, check=False)
        if found.returncode == 0:
            tags = sorted(line.rpartition("refs/tags/")[2] for line in found.stdout.splitlines())
            if tag not in tags:
                raise Refused(
                    f"tag {tag} not found at {source}\navailable tags: {', '.join(tags) or 'none'}"
                ) from None
        raise
    return tmp / "release", lock.LOCAL if local else source


def newest_tag(url: str, tmp: Path) -> str:
    out = install.git(tmp, "ls-remote", "--tags", "--refs", url).stdout
    tags = [line.rpartition("refs/tags/")[2] for line in out.splitlines()]
    tags = [t for t in tags if t.startswith("v") and is_release(t[1:])]
    if not tags:
        raise Refused(f"{url} has no vX.Y.Z release tags; pass --to")
    return max(tags, key=lambda t: versions.parse(t[1:]))


# --- the target side: this code is the release being installed ---


def next_command(args: argparse.Namespace, source: str) -> str:
    command = [".ravdo/ravdo", "upgrade", "--from", source]
    if args.to:
        command += ["--to", args.to]
    if args.force:
        command.append("--force")
    if args.sync_agents:
        command.append("--sync-agents")
    return shlex.join(command)


def next_step(args: argparse.Namespace, label: str) -> None:
    if label == lock.LOCAL:
        print("ravdo: source: local means a checkout; its path is not stored in the lock")
    source = str(init.REPO) if label == lock.LOCAL else label
    command = os.environ.get("RAVDO_UPGRADE_NEXT_COMMAND") or next_command(args, source)
    print(f"next: {command}")


def managed_message(listing: str) -> str:
    return (
        f"managed files differ from {lock.PATH}:{listing}\n"
        "move local changes out of .ravdo/ (plugins go in .ravdo-plugins/), "
        "or pass --force to replace them"
    )


def drift(root: Path, recorded: dict[str, str]) -> list[str]:
    """Managed files whose hash differs from the lock, plus files added or removed since."""
    now = lock.managed_files(root)
    return sorted(p for p in set(now) | set(recorded) if now.get(p) != recorded.get(p))


def leftovers(root: Path, differ: list[str]) -> list[str]:
    """Those of the `differ`ing files that an earlier pin unpacked and nobody changed: ravdo's own,
    of another version. They are there after a checkout of a commit that tracks the framework."""
    if not (differ and (root / pinned.STAMP).is_file()):
        return []
    try:
        left, _ = pinned.strays(root)
    except Refused:  # not a repository
        return []
    return [path for path in differ if path in left]


def refuse_untracked(root: Path) -> None:
    """--force replaces edited files because git has their old content. It has none of a file that
    it does not track, and an ignore rule can hide such a file from the check for a clean tree."""
    if others := pinned.strays(root)[1]:
        listing = "".join(f"\n  {p}" for p in others)
        raise Refused(
            f"git does not track these files, and an upgrade would lose them:{listing}\n"
            "move them out of .ravdo/ (plugins go in .ravdo-plugins/)"
        )


def notes(old: str, new: str) -> list[str]:
    path = init.FRAMEWORK / "CHANGELOG.md"
    if not path.is_file():
        return []
    return changelog.entries(path.read_text(encoding="utf-8"), old, new)


def new_pin(root: Path) -> pinned.Plan:
    """The pin for this release, once the project's own source has served it: --from may name
    another one, which the next clone would not know."""
    commit = lock.source_commit(init.REPO)
    return pinned.plan(root, init.FRAMEWORK, init.version(), commit, pinned.entry.PUBLIC)


def change_pin(cfg: config.Config, pin: pinned.Plan, label: str) -> None:
    """Write the new pin and entry file, unpack the release, and note it in the workflow's lock."""
    root = cfg.root
    folder, entry = root / pinned.FOLDER, pinned.entry
    shutil.copyfile(pin.tree / entry.ENTRY, folder / entry.ENTRY)
    shutil.copymode(pin.tree / entry.ENTRY, folder / entry.ENTRY)
    (root / pinned.IGNORE).write_text(pinned.IGNORE_TEXT, encoding="utf-8")
    (root / pinned.PIN).write_bytes(pinned.render(pin.pin))
    with pinned.refusing():
        entry.ready(folder)
    commit = lock.source_commit(init.REPO)
    agents = cfg.get("project", "agents")
    text = pinned.lock_text(root, pin.pin["version"], lock.clean_origin(label), commit, agents)
    path = cfg.workflow / lock.PATH
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def check_workflow(cfg: config.Config) -> None:
    """The workflow folder of a linked project must take the changes, and be clean, so that they
    are all there is to commit or to restore."""
    if problem := worker_linked.problem(cfg):
        raise Refused(problem)
    if cfg.linked and install.changed_paths(cfg.workflow):
        raise Refused(f"{cfg.workflow} has uncommitted changes; commit them first")


@dataclass(frozen=True)
class Release:
    """This release beside the installed one. `order` is 0 for the same version and positive for a
    newer release. A `stuck` pin may not run: an upgrade moves it to a release, also to the one of
    the same version."""

    label: str
    recorded: dict
    is_pinned: bool
    stuck: bool
    old: str
    new: str
    order: int


@dataclass(frozen=True)
class LocalChanges:
    """The managed files edited in the project, and its local price override as the upgrade finds it
    and as it leaves it. The two differ when an older refresh edited the managed seed."""

    edited: list[str]
    prices_before: bytes | None
    prices_after: bytes | None

    @property
    def listing(self) -> str:
        return "".join(f"\n  {p}" for p in self.edited)


@dataclass(frozen=True)
class UpgradePlan:
    """An upgrade that nothing refuses. `head` is the commit it starts from, `pin` the new pin when
    the pin changes."""

    release: Release
    local: LocalChanges
    pin: pinned.Plan | None
    message: str
    head: str


@dataclass(frozen=True)
class Outcome:
    """What an upgrade did: the committed `paths` and the `migrations` applied, or in `stopped` the
    exit status of an interrupted one."""

    paths: list[str]
    migrations: list[str]
    stopped: int = 0


def apply(cfg: config.Config, args: argparse.Namespace) -> int:
    release = compare_releases(cfg.root, args)
    if release.order == 0 and not args.sync_agents and not release.stuck:
        report_up_to_date(args, release)
        return 0
    ready_pin(cfg.root, release)
    local = find_local_changes(cfg.root, release)
    if args.check:
        report_check(cfg, args, release, local)
        return 0
    plan = plan_upgrade(cfg, args, release, local)
    outcome = execute(cfg, plan)
    if outcome.stopped:
        return outcome.stopped
    report_workflow(cfg)
    if args.sync_agents:
        report_sync(cfg, plan, outcome)
    else:
        report_upgrade(cfg, plan, outcome)
    return 0


def compare_releases(root: Path, args: argparse.Namespace) -> Release:
    """Refuses a downgrade, and --sync-agents with another version than the installed one."""
    is_pinned = pinned.is_pinned(root)
    recorded = installed(root)
    old, new = str(recorded["version"]), init.version()
    order = versions.compare(new, old)
    stuck = pinned.unnamed(root) and not args.sync_agents
    if order < 0:
        way = f". To run it, name its source with {pinned.entry.SET_SOURCE}" if stuck else ""
        raise Refused(f"v{new} is older than the installed v{old}; upgrade does not downgrade{way}")
    if order and args.sync_agents:
        raise Refused(f"--sync-agents works at the installed version v{old}; v{new} is a release")
    return Release(args.label or lock.LOCAL, recorded, is_pinned, stuck, old, new, order)


def ready_pin(root: Path, release: Release) -> None:
    """Unpack the pinned release, unless it may not run. Edited files are refused either way, with
    --force too: git has no copy of them."""
    if release.stuck:
        pinned.refuse_edits(root)
    else:
        pinned.ready(root)


def find_local_changes(root: Path, release: Release) -> LocalChanges:
    """Older price refreshes edited the managed seed. That is no edit to refuse: its bytes move into
    the local override, unless there is one already."""
    recorded = release.recorded.get("files", {})
    differ = [] if release.is_pinned else drift(root, recorded)
    left = leftovers(root, differ)
    edited = [path for path in differ if path not in left]
    override, seed = root / lock.LOCAL_PRICES, root / PRICE_SEED
    before = after = override.read_bytes() if override.is_file() else None
    if PRICE_SEED in edited and PRICE_SEED in recorded and seed.is_file():
        if after is None:
            after = seed.read_bytes()
        edited.remove(PRICE_SEED)
    return LocalChanges(edited, before, after)


def plan_upgrade(
    cfg: config.Config, args: argparse.Namespace, release: Release, local: LocalChanges
) -> UpgradePlan:
    """The refusals that --check does not make, all before anything is written."""
    root = cfg.root
    refuse_unsafe_tree(root, args, release, local)
    check_workflow(cfg)
    moves_pin = release.is_pinned and (release.order or release.stuck)
    pin = new_pin(root) if moves_pin else None
    if problem := init.block_problem(root, block_files(root, cfg)):
        raise Refused(problem)
    message = commit_message(args, release)
    return UpgradePlan(release, local, pin, message, install.head_commit(root))


def refuse_unsafe_tree(
    root: Path, args: argparse.Namespace, release: Release, local: LocalChanges
) -> None:
    """Refuse a tree in which an upgrade could lose work, or could not be undone with git."""
    pinned.refuse_stopped(root)
    if install.changed_paths(root):
        message = f"{root} has uncommitted changes; commit or stash them first{stopped_note(root)}"
        if local.edited:
            message += "\n" + managed_message(local.listing)
        raise Refused(message)
    if local.edited and not args.force:
        raise Refused(managed_message(local.listing))
    if not release.is_pinned:
        refuse_untracked(root)


def commit_message(args: argparse.Namespace, release: Release) -> str:
    if args.sync_agents:
        return f"Sync ravdo agent files (v{release.old})"
    if release.order == 0:
        return f"Pin the release ravdo v{release.new}"
    return f"Upgrade ravdo v{release.old} -> v{release.new}"


def execute(cfg: config.Config, plan: UpgradePlan) -> Outcome:
    """Change the tree and commit. A stop or a failure restores nothing but the ignored price
    override, and says how to restore the rest. `paths` is made here and filled by change_tree, so
    that a stop during the commit can still name the index repair."""
    root, before = cfg.root, plan.local.prices_before
    paths: list[str] = []
    with install.termination_raises() as ignore_termination:
        try:
            note_started(root, plan.head)
            applied = change_tree(cfg, plan, paths)
            marker_path(root).unlink(missing_ok=True)
        except (KeyboardInterrupt, install.Terminated) as err:
            ignore_termination()
            status = report_stop(root, err, plan.head, paths, before, cfg.workflow)
            return Outcome(paths, [], stopped=status)
        except Exception as err:
            if install.head_commit(root) == plan.head:
                report_restore(root, before, cfg.workflow)
            raise Refused(str(err)) from None
    return Outcome(paths, applied)


def change_tree(cfg: config.Config, plan: UpgradePlan, paths: list[str]) -> list[str]:
    """Write the release, migrate and commit; returns the migrations applied. `paths` gets what the
    commit holds just before it is made. In a pinned project --sync-agents may have nothing to
    commit."""
    root, release = cfg.root, plan.release
    copied = replace_framework(cfg, plan)
    init.apply_blocks(root, cfg)
    drop_claude_block(root, cfg)
    links = untracked_links(cfg)
    try:
        applied = migrations.run(cfg.workflow, release.old, release.new, root)
    except Exception as err:
        raise Refused(f"migration failed: {err}") from None
    if not release.is_pinned:
        lock.write(root, release.new, release.label, lock.source_commit(init.REPO))
    new_files = untracked(root, copied)
    paths += sorted({*install.changed_paths(root), *links, *new_files})
    if paths or not release.is_pinned:
        commit_with_repair(root, paths, plan.message, links)
    return applied


def replace_framework(cfg: config.Config, plan: UpgradePlan) -> list[str]:
    """Move the pin, or replace a committed framework and return the files copied: `git status`
    leaves out a new one that an ignore rule matches."""
    root, prices = cfg.root, plan.local.prices_after
    if plan.pin:
        change_pin(cfg, plan.pin, plan.release.label)
    if plan.release.is_pinned:
        return []
    shutil.rmtree(root / ".ravdo")
    copied = install.copy_framework(root, cfg.get("project", "agents"))
    if prices is not None:
        override = root / lock.LOCAL_PRICES
        override.parent.mkdir(parents=True, exist_ok=True)
        override.write_bytes(prices)
    return copied


def report_up_to_date(args: argparse.Namespace, release: Release) -> None:
    print(f"ravdo: up to date (v{release.old})")
    if args.check:
        next_step(args, release.label)


def report_check(
    cfg: config.Config, args: argparse.Namespace, release: Release, local: LocalChanges
) -> None:
    have = pinned.title(cfg.root) if release.is_pinned else f"v{release.old}"
    print(f"ravdo: installed {have}; available v{release.new} (source: {release.label})")
    if local.edited:
        print(f"ravdo: {managed_message(local.listing)}")
    print("\n\n".join(notes(release.old, release.new)) or "(no changelog entries)")
    name_pin(cfg)
    next_step(args, release.label)


def report_workflow(cfg: config.Config) -> None:
    """The user commits in a separate workflow repository."""
    if cfg.linked and (changed := install.changed_paths(cfg.workflow)):
        print(
            f"ravdo: changed {len(changed)} files of the workflow; commit it there: {cfg.workflow}"
        )


def report_sync(cfg: config.Config, plan: UpgradePlan, outcome: Outcome) -> None:
    print(f"ravdo: synced agent files for {', '.join(cfg.get('project', 'agents'))}")
    if outcome.paths or not plan.release.is_pinned:
        print(f"ravdo: {len(outcome.paths)} files changed, commit '{plan.message}'")
    else:
        print("ravdo: nothing to commit in the code repository")


def report_upgrade(cfg: config.Config, plan: UpgradePlan, outcome: Outcome) -> None:
    old, new, edited = plan.release.old, plan.release.new, plan.local.edited
    count = len(outcome.paths)
    print("\n\n".join(notes(old, new)))
    print(f"ravdo: migrations applied: {', '.join(outcome.migrations) or 'none'}")
    if edited:
        noun = "file" if len(edited) == 1 else "files"
        print(f"ravdo: replaced {len(edited)} locally edited managed {noun}:{plan.local.listing}")
        print("ravdo: the previous contents are in the commit before the upgrade commit")
    print(f"ravdo: upgraded v{old} -> v{new} ({count} files, commit '{plan.message}')")
    if plan.pin and "commit" in plan.pin.pin:
        print(f"ravdo: {plan.pin.note}")
    name_pin(cfg)


def name_pin(cfg: config.Config) -> None:
    """An upgrade never switches between a committed and a pinned framework (ADR-0011)."""
    if not cfg.linked and not pinned.is_pinned(cfg.root):
        print(
            "ravdo: git tracks all of ravdo's files here; `.ravdo/ravdo framework pin` keeps only "
            "their version and checksum in git"
        )


def untracked(root: Path, paths: list[str]) -> list[str]:
    known = set(install.git(root, "ls-files", "-z", "--", pinned.FOLDER).stdout.split("\0"))
    return [path for path in paths if path not in known]


def report_stop(
    root: Path,
    err: BaseException,
    head: str,
    paths: list[str],
    prices: bytes | None,
    workflow: Path | None = None,
) -> int:
    """Say what an interrupted upgrade left and how to go on; returns the exit status. `head` is the
    commit it started from, `prices` the local price override it found: git does not track that
    file, so without a new commit it is put back here. Nothing else is restored."""
    signum = getattr(err, "signum", signal.SIGINT)  # KeyboardInterrupt has none
    name = "Ctrl-C" if signum == signal.SIGINT else signal.Signals(signum).name
    previous = signal.signal(signal.SIGINT, signal.SIG_IGN)  # a second Ctrl-C; git inherits this
    try:
        committed = install.head_commit(root) != head
        with contextlib.suppress(OSError):  # after SIGHUP the terminal may be gone
            print(f"ravdo: upgrade stopped by {name}", file=sys.stderr)
        if committed:
            with contextlib.suppress(OSError):
                print("ravdo: the commit was made and is kept", file=sys.stderr)
                if paths:  # an empty list would make the repair reset every path
                    install.name_index_repair(root, paths, "upgrade")
        else:
            report_restore(root, prices, workflow)
    finally:
        signal.signal(signal.SIGINT, previous)
    return 128 + signum


def report_restore(root: Path, prices: bytes | None, workflow: Path | None = None) -> None:
    """Put back only the ignored override and name the restore for an uncommitted upgrade, also in
    a separate `workflow` folder that it changed."""
    problem = put_back_prices(root, prices)
    with contextlib.suppress(OSError):  # a closed terminal must not prevent the put-back
        if problem:
            print(f"ravdo: warning: {problem}", file=sys.stderr)
        print(
            "ravdo: nothing was committed, and the tree may be partly upgraded. It was "
            "clean before; restore it (this removes files created since) with:\n"
            f"  {restore_command(root)}",
            file=sys.stderr,
        )
        if workflow and workflow != root and install.changed_paths(workflow):
            git = ["git", "-C", str(workflow)]
            steps = ([*git, "restore", "--staged", "--worktree", "."], [*git, "clean", "-fdq"])
            print(
                "ravdo: the workflow folder was clean before too; restore it with:\n"
                f"  {' && '.join(shlex.join(step) for step in steps)}",
                file=sys.stderr,
            )


def marker_path(root: Path) -> Path:
    gitdir = install.git(root, "rev-parse", "--absolute-git-dir").stdout.strip()
    return Path(gitdir) / STARTED


def note_started(root: Path, head: str) -> None:
    """Remember the commit an upgrade began from, in the git directory. A stop that shows nothing
    (closed terminal, SIGKILL) leaves it, so the next upgrade or doctor can name the restore."""
    marker_path(root).write_text(head + "\n")


def unfinished_upgrade(root: Path) -> str:
    """The restore command when an earlier upgrade stopped before its commit and left the tree
    changed, else "". No marker, a new commit since, or a clean tree means nothing to restore."""
    try:
        started = marker_path(root).read_text().strip()
    except (OSError, subprocess.SubprocessError, Refused):  # no marker, or not a git tree
        return ""
    if started != install.head_commit(root) or not install.changed_paths(root):
        marker_path(root).unlink(missing_ok=True)  # restored or committed since: nothing to name
        return ""
    return restore_command(root)


def stopped_note(root: Path) -> str:
    """A line for a refusal: how to restore a tree an earlier upgrade left partly upgraded."""
    restore = unfinished_upgrade(root)
    return f"\n{STOPPED}; restore it with:\n  {restore}" if restore else ""


def put_back_prices(root: Path, data: bytes | None) -> str:
    """Give the local price override its old state; returns why that failed, or ""."""
    path = root / lock.LOCAL_PRICES
    try:
        if data is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
        install.put_back(path, data)
    except OSError as err:
        return f"could not put back {lock.LOCAL_PRICES}: {err}"
    return ""


def restore_command(root: Path) -> str:
    """The shell command that gives a tree that was clean before upgrade HEAD's state again. The
    last step removes new framework files that the project's ignore rules hide from the one before;
    it keeps local files (*.local.*). The marker an upgrade leaves is removed last."""
    git = ["git", "-C", str(root)]
    steps = (
        [*git, "restore", "--staged", "--worktree", "."],
        [*git, "clean", "-fdq"],
        [*git, "clean", "-fdqx", "-e", "*.local.*", "--", ".ravdo"],
        ["rm", "-f", "--", str(marker_path(root))],  # the hint ends once the tree is restored
    )
    return " && ".join(shlex.join(step) for step in steps)


def untracked_links(cfg: config.Config) -> list[str]:
    """The record links that git still tracks: the upgrade commit takes them out and leaves them on
    disk. The user commits in a separate workflow repository, so only its index changes."""
    links = record_links.tracked(cfg.workflow)
    if links and cfg.linked:
        gone = "\0".join(links)
        install.git(cfg.workflow, "update-index", "--force-remove", "-z", "--stdin", data=gone)
        return []
    return links


def commit_with_repair(root: Path, paths: list[str], message: str, untrack: list[str]) -> None:
    """Commit `paths`, of which `untrack` leave the repository and stay on disk. Keep a completed
    commit and name the index repair if its final update fails."""
    before = install.head_commit(root)
    try:
        install.commit(root, paths, message, untrack)
    except Exception:
        if install.head_commit(root) != before:
            print("ravdo: the commit was made and is kept", file=sys.stderr)
            install.name_index_repair(root, paths, "upgrade")
        raise


def block_files(root: Path, cfg: config.Config) -> list[str]:
    """The block files upgrade must be able to read. Without claude, CLAUDE.md is read only to
    drop a block, so one that has none is the project's own, in any encoding."""
    names = init.init_block_files(cfg.get("project", "agents"))
    if "CLAUDE.md" in names:
        return names
    try:
        if not blocks.mentions((root / "CLAUDE.md").read_bytes(), blocks.MD):
            return names
    except OSError:
        pass  # block_problem skips a missing file and names an unreadable one
    return list(init.TEXT_BLOCK_FILES)


def drop_claude_block(root: Path, cfg: config.Config) -> None:
    """A project without claude has no ravdo block in CLAUDE.md: the block is removed, and the file
    with it when nothing else is in it. Text outside the block stays. A CLAUDE.md that is the same
    file as AGENTS.md (a link either way) is left alone: the block in it is AGENTS.md's."""
    if "CLAUDE.md" in init.agent_files(cfg.get("project", "agents")):
        return
    claude, agents = root / "CLAUDE.md", root / "AGENTS.md"
    if claude.exists() and claude.samefile(agents):
        return
    blocks.remove(claude, blocks.MD, "# CLAUDE.md")
