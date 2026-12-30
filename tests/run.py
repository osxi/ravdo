"""Run the test modules in parallel, one process per module.

    python3 tests/run.py [--full] [--times] [--costs] [module ...]
    python3 tests/run.py [--full] --coverage <venv> [module ...]    (see cover.py)

RAVDO_JOBS caps the worker count (default: all CPUs). Tests marked `support.slow` are skipped
unless --full is given (it sets RAVDO_FULL=1 for the module processes).

The modules that took longest start first. `--times` prints the time and CPU time of each module
and keeps the time in durations.json; run it with --full on a quiet machine when the suite changed.
`--costs` prints JSON lines for every test and time outside tests, slowest CPU first, followed by
run totals. Process counts come from the whole machine's /proc/stat; use an idle machine.
Only one-job runs attribute process counts to tests and modules (CONTRIBUTING.md).

Every run measures its tests. When all pass, suite_budget.py compares them and, for a run of all
modules, the processes started with suite_budget.json; a full run on an idle machine can fail so.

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
from typing import NoReturn

HERE = Path(__file__).resolve().parent
TIMES = "durations.json"
XCRUN_CACHE = ("xcrun_db", b"XR1L")  # name and leading bytes of Apple's xcrun lookup cache


def process_count(path: Path = Path("/proc/stat")) -> int | None:
    try:
        for line in path.read_text().splitlines():
            fields = line.split()
            if fields and fields[0] == "processes":
                return int(fields[1])
    except (OSError, ValueError, IndexError):
        pass
    return None


def process_delta(before: int | None, after: int | None) -> int | str:
    return after - before if before is not None and after is not None else "not available"


def cost_module(directory: str, name: str, destination: str, serial: bool) -> NoReturn:
    """Run one module as `python -m unittest discover` does, exit code included, and write what each
    test cost; fixtures remain outside the per-test intervals."""
    import resource
    import unittest

    rows = []

    def snapshot():
        own = resource.getrusage(resource.RUSAGE_SELF)
        children = resource.getrusage(resource.RUSAGE_CHILDREN)
        return (
            time.monotonic(),
            own.ru_utime + own.ru_stime,
            children.ru_utime + children.ru_stime,
            process_count() if serial else None,
        )

    class CostResult(unittest.TextTestResult):
        active_test = None

        def startTest(self, test):
            super().startTest(test)
            self.before = snapshot()
            self.was_skipped = False
            self.active_test = test

        def addSkip(self, test, reason):
            if test is self.active_test:
                self.was_skipped = True
            super().addSkip(test, reason)

        def stopTest(self, test):
            after = snapshot()
            wall, own, children = [after[i] - self.before[i] for i in range(3)]
            row = {
                "test": test.id(),
                "secs": None if self.was_skipped else wall,
                "cpu": own + children,
                "own_cpu": own,
                "children_cpu": children,
            }
            if serial:
                row["processes"] = process_delta(self.before[3], after[3])
            rows.append(row)
            super().stopTest(test)

    class CostRunner(unittest.TextTestRunner):
        resultclass = CostResult

    sys.path.insert(0, directory)
    arguments = ["run.py", "discover", "-s", directory, "-p", f"{name}.py"]
    try:
        unittest.main(module=None, argv=arguments, testRunner=CostRunner)
    finally:
        Path(destination).write_text(json.dumps(rows), encoding="utf-8")


def report_costs(took: dict, rows: list[dict], processes: int | str) -> None:
    for row in sorted(rows, key=lambda row: -row["cpu"]):
        print(json.dumps(row))
    print(
        json.dumps(
            {
                "scope": "run",
                "cpu": sum(cpu for _, cpu in took.values()),
                "processes": processes,
            }
        )
    )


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
    name: str,
    env: dict,
    tmp: Path,
    directory: Path,
    costs: list | None = None,
    serial: bool = False,
) -> tuple[str, int, str, float, float]:
    """(name, exit code, output, seconds, CPU seconds); the last includes its child processes."""
    start = time.monotonic()
    private = tmp / name
    private.mkdir()
    destination = tmp / f"{name}.json"
    command = [
        sys.executable,
        str(HERE / "run.py"),
        "--cost-module",
        str(directory),
        name,
        str(destination),
        "serial" if serial else "parallel",
    ]
    before = process_count() if serial else None
    with subprocess.Popen(
        command,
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
    secs = time.monotonic() - start
    if costs is not None:
        rows = json.loads(destination.read_text()) if destination.is_file() else []
        outside = {
            "module": name,
            "phase": "outside tests",
            "secs": secs - sum(row["secs"] or 0 for row in rows),
            "cpu": cpu - sum(row["cpu"] for row in rows),
        }
        if serial:
            outside["module_processes"] = process_delta(before, process_count())
        costs.extend([*rows, outside])
    return name, rc, out, secs, cpu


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
    import suite_budget

    full = "--full" in argv
    names = [a for a in argv if not a.startswith("--")]
    complete = not names
    names = names or sorted(p.stem for p in directory.glob("test_*.py"))
    jobs = int(os.environ.get("RAVDO_JOBS") or os.cpu_count() or 1)
    env = {**os.environ, "RAVDO_FULL": "1" if full else ""}
    env.pop("RAVDO_JOBS", None)  # a nested ravdo run must not inherit this cap
    show_costs = "--costs" in argv
    costs = []
    budget = suite_budget.load(directory)
    load_before = suite_budget.suite_limits().snapshot() if budget else None
    before = process_count() if budget or show_costs else None
    start = time.monotonic()
    failed, took = [], {}
    order = longest_first(names, directory)
    tmp = Path(tempfile.mkdtemp(prefix="ravdo-tests-"))
    try:
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            for name, rc, out, secs, cpu in pool.map(
                lambda n: run_module(n, env, tmp, directory, costs, show_costs and jobs <= 1), order
            ):
                took[name] = (secs, cpu)
                if rc:
                    failed.append(name)
                    print(f"--- {name} FAILED ({secs:.1f}s)\n{out}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    elapsed = time.monotonic() - start
    processes = process_delta(before, process_count() if budget or show_costs else None)
    if "--times" in argv:
        record(took, directory)
    if show_costs:
        report_costs(took, costs, processes)
    over = []
    if budget and not failed:
        over = suite_budget.judge(
            budget,
            suite_budget.Suite(
                full=full,
                complete=complete,
                rows=costs,
                processes=processes if isinstance(processes, int) else None,
                secs=elapsed,
                jobs=jobs,
                others=suite_budget.others_since(load_before),
            ),
        )
    mode = "full" if full else "fast"
    status = f"FAILED: {', '.join(sorted(failed) or over)}" if failed or over else "OK"
    print(
        f"{len(names)} modules ({mode}, {jobs} jobs) in {elapsed:.1f}s, "
        f"{sum(cpu for _, cpu in took.values()):.0f} CPU s: {status}"
    )
    return 1 if failed or over else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cost-module"]:
        cost_module(*sys.argv[2:5], sys.argv[5] == "serial")
    sys.exit(main(sys.argv[1:]))
