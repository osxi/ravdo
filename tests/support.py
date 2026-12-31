"""Test support: put the framework's library on sys.path."""

import contextlib
import importlib.util
import io
import marshal
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
import unittest
import warnings
from collections.abc import Callable, Iterator
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import NoReturn
from unittest.mock import patch

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "framework" / "lib"))
# A redirected telemetry store would be shared by every test project.
os.environ.pop("RAVDO_TELEMETRY_DIR", None)
# A linked workflow folder would be every test project's, and the tests write to it.
for _name in ("RAVDO_WORKFLOW", "RAVDO_CODE_ROOT"):
    os.environ.pop(_name, None)
# A test project's check must not count the real checks on this machine, or they it (RV-338).
# A test that clears RAVDO_* for a real CLI adds SHARE_OFF back.
# Nor may one fetch ravdo from the network or fill the user's cache (RV-374): a test of the pinned
# framework names its own two folders, and tests/run.py reports a cache that another one made.
SHARE_OFF = {
    "RAVDO_CPU_DIR": "off",
    "RAVDO_CACHE": os.path.join(tempfile.gettempdir(), "ravdo-stray-cache"),
    "RAVDO_SOURCE": os.path.join(tempfile.gettempdir(), "ravdo-no-source"),
}
os.environ.update(SHARE_OFF)
# A commit starts git's maintenance in the background: its lock file comes and goes under a test
# that copies or walks the repository (seen on macOS and Linux). A test that clears GIT_* for a
# clean environment adds NO_MAINTENANCE back.
NO_MAINTENANCE = {
    "GIT_CONFIG_COUNT": "1",
    "GIT_CONFIG_KEY_0": "maintenance.auto",
    "GIT_CONFIG_VALUE_0": "false",
}
os.environ.update(NO_MAINTENANCE)


def slow(obj):
    """Mark a test or class as full-only: skipped unless RAVDO_FULL is set (`test --full`)."""
    import os
    import unittest

    return unittest.skipUnless(os.environ.get("RAVDO_FULL"), "slow: runs under test --full")(obj)


def mkdtemp(**kwargs) -> Path:
    """A resolved temp directory removed when the test module finishes."""
    path = Path(tempfile.mkdtemp(**kwargs)).resolve()
    unittest.addModuleCleanup(shutil.rmtree, path, True)
    return path


def git(where: Path, *args: str) -> str:
    """The output of a git command that has to work."""
    done = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True)
    if done.returncode:
        raise AssertionError(f"git {' '.join(args)} failed in {where}: {done.stderr}")
    return done.stdout.strip()


def two_clones(at: Path, files: dict[str, str]) -> tuple[Path, Path, Path]:
    """(bare remote, clone a, clone b) under `at`: both clones on `main`, which has `files` and
    tracks the remote's (ADR-0012). The two coordinators have different git names."""
    remote, clones = at / "remote.git", (at / "a", at / "b")
    at.mkdir(parents=True, exist_ok=True)
    git(at, "init", "-q", "--bare", "-b", "main", str(remote))
    for clone in clones:
        git(at, "clone", "-q", str(remote), str(clone))
        git(clone, "symbolic-ref", "HEAD", "refs/heads/main")
        git(clone, "config", "user.name", f"coordinator {clone.name}")
        git(clone, "config", "user.email", f"{clone.name}@example.invalid")  # privacy-ok
    for rel, text in files.items():
        path = clones[0] / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    git(clones[0], "add", "-A")
    git(clones[0], "commit", "-qm", "base")
    git(clones[0], "push", "-q", "-u", "origin", "main")
    git(clones[1], "pull", "-q", "origin", "main")
    git(clones[1], "branch", "-q", "--set-upstream-to=origin/main", "main")
    return remote, *clones


TEMPLATES: dict[tuple, Path] = {}  # built once per test module, copied for each test


def template(key: tuple, build) -> Path:
    """The directory `build(path)` made for `key` the first time. Tests copy it and never change
    it, so the work of a source tree or an install is not repeated for every test (RV-337)."""
    if key not in TEMPLATES:
        path = mkdtemp(prefix="ravdo-template-") / "t"
        build(path)
        TEMPLATES[key] = path
        unittest.addModuleCleanup(TEMPLATES.pop, key, None)  # the module takes the files with it
    return TEMPLATES[key]


COMMIT_DATE = "2025-01-02T03:04:05Z"


def prepared(build, *args) -> Path:
    """The template of the git repositories that `build(path, *args)` makes, one for each builder
    and arguments. Their commits have the date COMMIT_DATE, so equal builds have equal ids."""
    dates = {"GIT_AUTHOR_DATE": COMMIT_DATE, "GIT_COMMITTER_DATE": COMMIT_DATE}

    def dated(path: Path) -> None:
        with patch.dict(os.environ, dates):
            build(path, *args)

    return template((build, repr(args)), dated)


def copy_repositories(at: Path, build, *args) -> None:
    """Make `at` what `build(at, *args)` would make it, without starting git: a copy of the
    template (RV-437). `at` may exist and hold other things."""
    made = prepared(build, *args)
    shutil.copytree(made, at, symlinks=True, dirs_exist_ok=True)
    repoint(at, made)


def repoint(at: Path, made: Path) -> None:
    """Rewrite as text each path into `made` that git has stored in its copy `at`: remotes and
    settings in `config`, both pointers between a checkout and its worktree, and FETCH_HEAD.

    Git stores a path as it was given or resolved. Both spellings are replaced, the longer first,
    because on macOS the resolved one contains the other.
    """
    old = sorted({str(made), str(made.resolve())}, key=len, reverse=True)
    new = str(at.resolve()).encode()
    for path in git_files(at):
        before = after = path.read_bytes()
        for spelling in old:
            after = after.replace(spelling.encode(), new)
        if after != before:
            path.write_bytes(after)


def git_files(at: Path) -> Iterator[Path]:
    """The files in `at` in which git may store a path: those of every git directory except its
    objects, and the `.git` file of every worktree."""
    for folder, names, files in os.walk(at):
        here = Path(folder)
        if "HEAD" in files and "objects" in names:
            yield from (here / name for name in files)
            for name in set(names) - {"objects"}:
                yield from (path for path in (here / name).rglob("*") if path.is_file())
            names.clear()
        elif ".git" in files:
            yield here / ".git"


BYTECODE: dict[Path, tuple[bytes, bytes]] = {}  # module in lib/ -> (source, .pyc)


def precompile(framework: Path) -> None:
    """Give a copy of the framework the bytecode of this checkout, or each copy would compile every
    module again, on every start under PYTHONDONTWRITEBYTECODE (RV-402).

    Only for a file with the same bytes, and Python compares the hash in the .pyc with the source
    when it loads one, so a file that a test changes is compiled as usual. A copy that has caches
    is left alone.
    """
    home, lib = REPO / "framework" / "lib", framework / "lib"
    if not (lib / "ravdo").is_dir() or lib.resolve() == home or any(lib.rglob("__pycache__")):
        return
    if not BYTECODE:
        for path in home.rglob("*.py"):
            code = SourceFileLoader(path.stem, str(path)).get_code(path.stem)
            text = path.read_bytes()
            flags = (0b11).to_bytes(4, "little")  # checked hash
            head = importlib.util.MAGIC_NUMBER + flags + importlib.util.source_hash(text)
            BYTECODE[path.relative_to(home)] = (text, head + marshal.dumps(code))
    for rel, (text, compiled) in BYTECODE.items():
        source = lib / rel
        if source.is_file() and source.read_bytes() == text:
            cached = Path(importlib.util.cache_from_source(str(source)))
            cached.parent.mkdir(exist_ok=True)
            cached.write_bytes(compiled)


@contextlib.contextmanager
def only_check(*names: str):
    """Conformance suites run just these checks, in the order of the suite: for a test of what one
    check refuses, where another test runs the whole suite on the same adapter (RV-402).

    Checks share state, so name those that the check needs too: `claim` needs the task of `create`.
    AssertionError for a name that no check had: nothing would have been tested.
    """
    from ravdo import adapter_conformance

    if not names:
        raise AssertionError("only_check: name a check")
    real, offered = adapter_conformance.Suite.check, []

    def check(suite, label, test):
        offered.append(label)
        if label in names:
            real(suite, label, test)

    with patch.object(adapter_conformance.Suite, "check", check):
        yield
    unknown = [name for name in names if name not in offered]
    if unknown:
        raise AssertionError(
            f"no check named {', '.join(map(repr, unknown))}; the suite has "
            f"{', '.join(map(repr, dict.fromkeys(offered)))}"
        )


def advertising(real: Path, paths: list[str]) -> Path:
    """An adapter that forwards every verb to `real` and adds `paths` to its capabilities."""
    wrapper = mkdtemp() / "ravdo-adapter-advertising"
    wrapper.write_text(
        f"""#!{sys.executable}
import json, os, subprocess, sys

args = [{str(real)!r}, *sys.argv[1:]]
if sys.argv[1] != "capabilities":
    os.execv(args[0], args)
done = subprocess.run(args, input=sys.stdin.read(), capture_output=True, text=True)
print(json.dumps({{**json.loads(done.stdout), "paths": {paths!r}}}))
"""
    )
    wrapper.chmod(0o755)
    return wrapper


def fake_herdr(case: unittest.TestCase, source: str) -> None:
    """Until `case` ends, answer ravdo's `herdr` calls by running `source` in this process.

    `source` is the fake `herdr` script the test put on PATH: the same code sees the same
    arguments and environment, without a Python start per call, which was most of the worker
    tests' time (RV-352). Another `herdr` on PATH is started as usual, and
    test_launcher.LauncherConformanceTest starts its fake ones through the real function.
    """
    from unittest import mock

    from ravdo import launcher_herdr, monitor_herdr

    real, code = launcher_herdr.herdr, compile(source, "fake-herdr", "exec")

    def herdr(*args: str) -> subprocess.CompletedProcess:
        found = shutil.which("herdr")
        # Bytes: the other `herdr` may be the installed binary, which is not text.
        if not found or Path(found).read_bytes() != source.encode():
            return real(*args)
        out, err, rc = io.StringIO(), io.StringIO(), 0
        with (
            mock.patch.object(sys, "argv", [found, *args]),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
            warnings.catch_warnings(),
        ):
            warnings.simplefilter("ignore", ResourceWarning)  # the script leaves files to exit
            try:
                exec(code, {"__name__": "__main__"})
            except SystemExit as stop:
                rc = stop.code or 0
            except Exception:  # as a crashed script: the traceback and exit 1
                traceback.print_exc()
                rc = 1
        return subprocess.CompletedProcess(["herdr", *args], rc, out.getvalue(), err.getvalue())

    for module in (launcher_herdr, monitor_herdr):  # monitor_herdr imports the name
        patcher = mock.patch.object(module, "herdr", herdr)
        patcher.start()
        case.addCleanup(patcher.stop)


def contain_temp() -> Path:
    """Send tempfile's default directory to a private one until the module finishes.

    For code under test that leaks scratch directories of its own; the leak lands in a
    directory this module removes instead of the runner's per-module TMPDIR.
    """
    from unittest import mock

    path = mkdtemp()
    patcher = mock.patch.object(tempfile, "tempdir", str(path))
    patcher.start()
    unittest.addModuleCleanup(patcher.stop)
    return path


def process_ends_here(place: Path, second_run: Callable[[], None]) -> None:
    """Call `second_run` as if this process had been killed at this point, then go on as if nothing
    had happened. AssertionError when the second run failed.

    The second run is a fork's, on a copy of `place` at the same path, because git's worktrees name
    each other by absolute paths. It starts right here, and the fork exits after it, so the frames
    of the stopped run are never left: no `finally` of theirs cleans up, as in a killed process.
    """
    original = place.with_name(f"{place.name}.original")
    report = place.with_name(f"{place.name}.report")
    place.rename(original)
    try:
        shutil.copytree(original, place, symlinks=True)
        fork = os.fork()
        if not fork:
            _run_and_exit(second_run, report)
        code = os.waitstatus_to_exitcode(os.waitpid(fork, 0)[1])
    finally:
        shutil.rmtree(place, ignore_errors=True)
        original.rename(place)
    if code:
        why = report.read_text() if report.exists() else "it left no traceback"
        report.unlink(missing_ok=True)
        raise AssertionError(f"the second run ended with exit code {code}:\n{why}")


def _run_and_exit(run: Callable[[], None], report: Path) -> NoReturn:
    """The life of a fork, whatever happens in it: it must never return to the test runner."""
    code = 1
    try:
        run()
        _save_coverage()
        code = 0
    except BaseException:
        report.write_text(traceback.format_exc())
    finally:
        os._exit(code)


def _save_coverage() -> None:
    """`os._exit` skips the exit handler in which coverage.py saves what a process ran."""
    coverage = sys.modules.get("coverage")
    running = coverage and coverage.Coverage.current()
    if running:
        running.stop()
        running.save()


class Stops:
    """Called with the name of each step of a run before the step: the process ends there, and
    `second_run` has to complete what is in `place`.

    One run is enough for all stops, since it goes on after each (process_ends_here). `chosen` says
    by its number whether a step is stopped before. `seen` are the names of all steps, `stopped`
    those of the chosen ones. A failure is a subtest's with the step's number and name, and the
    next stops are still made.
    """

    def __init__(
        self,
        case: unittest.TestCase,
        place: Path,
        second_run: Callable[[], None],
        chosen: Callable[[int], object] = lambda number: True,
    ):
        self.case, self.place, self.second_run, self.chosen = case, place, second_run, chosen
        self.seen: list[str] = []
        self.stopped: list[str] = []
        self.in_second_run = False

    def __call__(self, step: str) -> None:
        if self.in_second_run:
            return
        number = len(self.seen)
        self.seen.append(step)
        if self.chosen(number):
            self.stopped.append(step)
            with self.case.subTest(step=f"{number} {step[:60]}"):
                process_ends_here(self.place, self._run_again)

    def _run_again(self) -> None:
        self.in_second_run = True
        self.second_run()
