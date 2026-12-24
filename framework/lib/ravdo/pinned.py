"""The pinned framework of a project with a separate workflow repository (ADR-0009 point 8).

The entry file (`framework/ravdo`) fetches, checks and unpacks a pinned release, because it runs
before anything here exists. This module loads it for the commands that make, change or drop a pin:
`workflow external|internal`, `init --workflow`, `upgrade` and `worker prepare`.
"""

import contextlib
import importlib.machinery
import importlib.util
import json
import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import init, install, lock

FOLDER = ".ravdo"
IGNORE_TEXT = (
    "# Everything else here is unpacked by ./ravdo.\n/*\n!/.gitignore\n!/pin.json\n!/ravdo\n"
)


def _load():
    path = init.FRAMEWORK / "ravdo"
    loader = importlib.machinery.SourceFileLoader("ravdo_entry", str(path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


entry = _load()
shown = entry.shown
PIN = f"{FOLDER}/{entry.PIN}"
IGNORE = f"{FOLDER}/{entry.IGNORE}"
STAMP = f"{FOLDER}/{entry.STAMP}"
LOCK = f"{FOLDER}/{entry.LOCK}"
TRACKED = (IGNORE, PIN, f"{FOLDER}/{entry.ENTRY}")


@contextlib.contextmanager
def refusing():
    """What the entry file raises, as the refusal every command here already reports."""
    try:
        yield
    except (entry.PinError, subprocess.SubprocessError) as err:
        raise install.Refused(str(err)) from None


def is_pinned(root: Path) -> bool:
    return (root / PIN).is_file()


def read(root: Path) -> dict:
    with refusing():
        return entry.read_pin(root / FOLDER)


def render(pin: dict) -> bytes:
    return (json.dumps(pin, sort_keys=True, indent=2) + "\n").encode()


def source(root: Path) -> str:
    with refusing():
        return entry.source(root / FOLDER)


def ready(root: Path) -> None:
    """Unpack the pinned release in `root`, or refuse; nothing to do without a pin."""
    if is_pinned(root):
        with refusing():
            entry.ready(root / FOLDER)


def edited(root: Path) -> list[str]:
    return [f"{FOLDER}/{rel}" for rel in entry.edited(root / FOLDER)]


def unpack_for_worker(root: Path, worktree: Path) -> None:
    """ready() for a new worktree. The main checkout's copy goes into the cache when that lost it,
    so a launch needs no network."""
    if not is_pinned(worktree):
        return
    with refusing(), contextlib.suppress(OSError):
        if (root / FOLDER).is_dir():
            found = entry.checksum(entry.entries(root / FOLDER))
            if found == read(worktree)["sha256"]:
                entry.keep(root / FOLDER)
    ready(worktree)


def differences(mine: dict, theirs: dict) -> list[str]:
    """The files of an installed framework that a release does not have the same way. The worker
    files of agents the project does not use may be missing (init.skipped_framework_files)."""
    optional = init.skipped_framework_files([])
    return sorted(
        rel
        for rel in {*mine, *theirs}
        if mine.get(rel) != theirs.get(rel) and (rel in mine or rel not in optional)
    )


def pin_for(framework: Path, version: str, commit: str, origin: str) -> dict:
    """The pin for an installed framework, made only after `origin` served the same files: the
    release's tag, else the commit it was installed from. The release is in the cache then."""
    commit = commit if re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", commit) else ""
    mine, problems = entry.entries(framework), []
    for ref in filter(None, ("tag", commit)):
        with tempfile.TemporaryDirectory(prefix="ravdo-fetch-") as tmp, refusing():
            try:
                tree = entry.download(origin, version, commit if ref == commit else None, Path(tmp))
            except entry.PinError as err:
                problems.append(str(err).splitlines()[0])
                continue
            theirs = entry.entries(tree)
            if other := differences(mine, theirs):
                named = f"commit {commit[:12]}" if ref == commit else f"v{version}"
                more = f" and {len(other) - 5} more" if len(other) > 5 else ""
                problems.append(f"{named} there differs in {', '.join(other[:5])}{more}")
                continue
            try:
                entry.keep(tree)
            except OSError as err:
                raise install.Refused(f"cannot write the cache: {err}") from None
            pin = {"version": version, "sha256": entry.checksum(theirs)}
            return {**pin, "commit": commit} if ref == commit else pin
    raise install.Refused(
        f"the installed ravdo v{version} cannot be fetched from {entry.shown(origin)}, so another "
        "clone or CI could not get it:\n- " + "\n- ".join(problems) + "\n"
        "Upgrade to a release first, or name a source that has this version with "
        f"{entry.SET_SOURCE}"
    )


@dataclass(frozen=True)
class Plan:
    """A pin that its source has served, ready to be written."""

    pin: dict
    setting: str  # what to put in this clone's git config as the source; "" for nothing
    note: str  # what to tell the user about other clones; "" for nothing

    @property
    def tree(self) -> Path:
        """The release, which pin_for() put in the cache."""
        return entry.cache() / self.pin["sha256"]

    def stamp(self) -> bytes:
        return entry.manifest(entry.entries(self.tree)).encode("utf-8", "surrogateescape")


def plan(root: Path | None, framework: Path, version: str, commit: str, fallback: str) -> Plan:
    """The plan to pin `framework` in the project at `root` (None before it is a repository). Its
    source is the configured one, else `fallback`, which is then stored for this clone."""
    with refusing():
        chosen = entry.configured(root)
    setting = "" if chosen or fallback == entry.PUBLIC else fallback
    chosen = chosen or fallback
    pin = pin_for(framework, version, commit, chosen)
    note = ""
    if chosen != entry.PUBLIC:
        note = (
            f"this clone gets ravdo from {entry.shown(chosen)}, which no tracked file says; in "
            f"another clone set it with {entry.SET_SOURCE}"
        )
    return Plan(pin, setting, note)


def plan_installed(root: Path) -> Plan | None:
    """The plan for the framework committed in `root`; None when `.ravdo` is only a link."""
    if (root / FOLDER).is_symlink():
        return None
    try:
        recorded = json.loads((root / lock.PATH).read_text(encoding="utf-8"))
        version, commit = str(recorded["version"]), str(recorded.get("source_commit", ""))
        origin = str(recorded.get("source", lock.LOCAL))
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as err:
        raise install.Refused(f"cannot read {lock.PATH}: {err!r}") from None
    fallback = entry.PUBLIC if origin == lock.LOCAL else origin
    return plan(root, root / FOLDER, version, commit, fallback)


def lock_text(root: Path, version: str, origin: str, commit: str, agents: list[str]) -> str:
    """The lock.json a committed install of the unpacked files would have."""
    left_out = {f"{FOLDER}/{rel}" for rel in init.skipped_framework_files(agents)}
    files = {
        rel: digest
        for rel, digest in lock.managed_files(root).items()
        if rel not in {*left_out, PIN, IGNORE}
    }
    return lock.render(version, origin, commit, files)
