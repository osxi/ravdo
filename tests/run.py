"""Run the test modules in parallel, one process per module.

    python3 tests/run.py [--full] [module ...]

RAVDO_JOBS caps the worker count (default: all CPUs). Tests marked `support.slow` are skipped
unless --full is given (it sets RAVDO_FULL=1 for the module processes).
"""

import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_module(name: str, env: dict) -> tuple[str, int, str, float]:
    start = time.monotonic()
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(HERE), "-p", f"{name}.py"],
        capture_output=True,
        text=True,
        env=env,
        cwd=HERE.parent,
    )
    return name, proc.returncode, proc.stdout + proc.stderr, time.monotonic() - start


def main(argv: list[str]) -> int:
    full = "--full" in argv
    names = [a for a in argv if not a.startswith("--")]
    names = names or sorted(p.stem for p in HERE.glob("test_*.py"))
    jobs = int(os.environ.get("RAVDO_JOBS") or os.cpu_count() or 1)
    env = {**os.environ, "RAVDO_FULL": "1" if full else ""}
    env.pop("RAVDO_JOBS", None)  # a nested ravdo run must not inherit this cap
    start = time.monotonic()
    failed = []
    # Longest modules first so the pool finishes together.
    order = sorted(names, key=lambda n: -(HERE / f"{n}.py").stat().st_size)
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        for name, rc, out, secs in pool.map(lambda n: run_module(n, env), order):
            if rc:
                failed.append(name)
                print(f"--- {name} FAILED ({secs:.1f}s)\n{out}")
    mode = "full" if full else "fast"
    status = f"FAILED: {', '.join(sorted(failed))}" if failed else "OK"
    print(
        f"{len(names)} modules ({mode}, {jobs} jobs) in {time.monotonic() - start:.1f}s: {status}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
