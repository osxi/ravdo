"""Run the test modules in parallel, one process per module.

    python3 tests/run.py [--full] [module ...]

RAVDO_JOBS caps the worker count (default: all CPUs). Tests marked `support.slow` are skipped
unless --full is given (it sets RAVDO_FULL=1 for the module processes).

Each module process gets its own TMPDIR under one per-run directory. A module that leaves
entries there fails and the leaked names are printed; the whole per-run directory is removed
afterward, so a crash or a leak never reaches the shared system temp directory.

Apple's xcrun (behind the /usr/bin shims for git, python3, cc, ...) caches tool lookups in
$TMPDIR/xcrun_db. That file is a platform cache, not a test leak, so it is ignored when it is a
regular file with xcrun's header; anything else with that name still counts as a leak.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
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


def run_module(name: str, env: dict, tmp: Path, directory: Path) -> tuple[str, int, str, float]:
    start = time.monotonic()
    private = tmp / name
    private.mkdir()
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(directory), "-p", f"{name}.py"],
        capture_output=True,
        text=True,
        env={**env, "TMPDIR": str(private)},
        cwd=HERE.parent,
    )
    out, rc = proc.stdout + proc.stderr, proc.returncode
    leaked = sorted(p.name for p in private.iterdir() if not is_platform_cache(p))
    if leaked:
        rc = rc or 1
        out += f"\nleaked temp entries ({len(leaked)}): {', '.join(leaked[:20])}"
        out += f" ... and {len(leaked) - 20} more\n" if len(leaked) > 20 else "\n"
    return name, rc, out, time.monotonic() - start


def main(argv: list[str], directory: Path = HERE) -> int:
    full = "--full" in argv
    names = [a for a in argv if not a.startswith("--")]
    names = names or sorted(p.stem for p in directory.glob("test_*.py"))
    jobs = int(os.environ.get("RAVDO_JOBS") or os.cpu_count() or 1)
    env = {**os.environ, "RAVDO_FULL": "1" if full else ""}
    env.pop("RAVDO_JOBS", None)  # a nested ravdo run must not inherit this cap
    start = time.monotonic()
    failed = []
    # Longest modules first so the pool finishes together.
    order = sorted(names, key=lambda n: -(directory / f"{n}.py").stat().st_size)
    tmp = Path(tempfile.mkdtemp(prefix="ravdo-tests-"))
    try:
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            for name, rc, out, secs in pool.map(
                lambda n: run_module(n, env, tmp, directory), order
            ):
                if rc:
                    failed.append(name)
                    print(f"--- {name} FAILED ({secs:.1f}s)\n{out}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mode = "full" if full else "fast"
    status = f"FAILED: {', '.join(sorted(failed))}" if failed else "OK"
    print(
        f"{len(names)} modules ({mode}, {jobs} jobs) in {time.monotonic() - start:.1f}s: {status}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
