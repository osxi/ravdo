"""Run the test modules in parallel, one process per module.

    python3 tests/run.py [--full] [--times] [module ...]
    python3 tests/run.py [--full] --coverage <venv> [module ...]    (see cover.py)

RAVDO_JOBS caps the worker count (default: all CPUs). Tests marked `support.slow` are skipped
unless --full is given (it sets RAVDO_FULL=1 for the module processes).

The modules that took longest start first. `--times` prints the time and CPU time of each module
and keeps the time in durations.json; run it with --full on a quiet machine when the suite changed.

Each module process gets its own TMPDIR under one per-run directory. A module that leaves
entries there fails and the leaked names are printed; the whole per-run directory is removed
afterward, so a crash or a leak never reaches the shared system temp directory.

Apple's xcrun (behind the /usr/bin shims for git, python3, cc, ...) caches tool lookups in
$TMPDIR/xcrun_db. That file is a platform cache, not a test leak, so it is ignored when it is a
regular file with xcrun's header; anything else with that name still counts as a leak.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIMES = "durations.json"
XCRUN_CACHE = ("xcrun_db", b"XR1L")  # name and leading bytes of Apple's xcrun lookup cache


def is_platform_cache(path: Path) -> bool:
    name, magic = XCRUN_CACHE
    if path.name != name or path.is_symlink() or not path.is_file():
        return False
    try:
        with path.open("rb") as handle:
            return handle.read(len(magic)) == magic
    except OSError:
        return False


def longest_first(names: list[str], directory: Path) -> list[str]:
    """The order to start in, so that the pool finishes together: by the time each took when last
    measured. A module without one goes first, the largest file first."""
    try:
        times = json.loads((directory / TIMES).read_text(encoding="utf-8"))
    except FileNotFoundError:
        times = {}
    size = {name: (directory / f"{name}.py").stat().st_size for name in names}
    return sorted(names, key=lambda n: (n in times, -times.get(n, 0), -size[n]))


def run_module(
    name: str, env: dict, tmp: Path, directory: Path
) -> tuple[str, int, str, float, float]:
    """(name, exit code, output, seconds, CPU seconds); the last includes its child processes."""
    start = time.monotonic()
    private = tmp / name
    private.mkdir()
    with subprocess.Popen(
        [sys.executable, "-m", "unittest", "discover", "-s", str(directory), "-p", f"{name}.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env={**env, "TMPDIR": str(private)},
        cwd=HERE.parent,
    ) as proc:
        out = proc.stdout.read()
        _, status, used = os.wait4(proc.pid, 0)
        rc = proc.returncode = os.waitstatus_to_exitcode(status)
    cpu = used.ru_utime + used.ru_stime
    leaked = sorted(p.name for p in private.iterdir() if not is_platform_cache(p))
    if leaked:
        rc = rc or 1
        out += f"\nleaked temp entries ({len(leaked)}): {', '.join(leaked[:20])}"
        out += f" ... and {len(leaked) - 20} more\n" if len(leaked) > 20 else "\n"
    return name, rc, out, time.monotonic() - start, cpu


def record(took: dict[str, tuple[float, float]], directory: Path) -> None:
    """Print the time of each module and keep it for the next run's order."""
    path = directory / TIMES
    old = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    for name, (secs, cpu) in sorted(took.items(), key=lambda item: -item[1][1]):
        print(f"{name:<36} {secs:6.1f} s {cpu:6.1f} CPU s")
        old[name] = round(secs, 1)
    kept = {name: old[name] for name in sorted(old) if (directory / f"{name}.py").is_file()}
    path.write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str], directory: Path = HERE) -> int:
    if "--coverage" in argv:
        import cover

        return cover.main(list(argv))
    full = "--full" in argv
    names = [a for a in argv if not a.startswith("--")]
    names = names or sorted(p.stem for p in directory.glob("test_*.py"))
    jobs = int(os.environ.get("RAVDO_JOBS") or os.cpu_count() or 1)
    env = {**os.environ, "RAVDO_FULL": "1" if full else ""}
    env.pop("RAVDO_JOBS", None)  # a nested ravdo run must not inherit this cap
    start = time.monotonic()
    failed, took = [], {}
    order = longest_first(names, directory)
    tmp = Path(tempfile.mkdtemp(prefix="ravdo-tests-"))
    try:
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            for name, rc, out, secs, cpu in pool.map(
                lambda n: run_module(n, env, tmp, directory), order
            ):
                took[name] = (secs, cpu)
                if rc:
                    failed.append(name)
                    print(f"--- {name} FAILED ({secs:.1f}s)\n{out}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if "--times" in argv:
        record(took, directory)
    mode = "full" if full else "fast"
    status = f"FAILED: {', '.join(sorted(failed))}" if failed else "OK"
    print(
        f"{len(names)} modules ({mode}, {jobs} jobs) in {time.monotonic() - start:.1f}s, "
        f"{sum(cpu for _, cpu in took.values()):.0f} CPU s: {status}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
