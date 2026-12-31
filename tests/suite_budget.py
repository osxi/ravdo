"""What the suite may cost: processes started by a complete run, and the time of a single test.

suite_budget.json, next to the test modules, holds the numbers; without it nothing is judged.
`processes` caps the total of each tier, `test_secs` caps the wall time and the CPU time of one
test, and `expensive_tests` lists the tests that were over or near it when the limit was set. That
list may only shrink: a test that needs less than CHEAP_AGAIN_SHARE of the limit should leave it.

A full run over a number fails only when it was uncontended, by the rules of ravdo's suite time
limits (framework/docs/process/checks.md) and two of its own: a coverage run is never judged, and
the process total is not judged when other programs start more than QUIET_PROCESSES_PER_SECOND and
at that rate started all of the excess, because the kernel counts processes for the whole machine. A
fast run prints the same lines and does not fail.
"""

import json
import os
import sys
import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import run

NAME = "suite_budget.json"
QUIET_PROCESSES_PER_SECOND = 5.0
SAMPLE_SECS = 4.0
CHEAP_AGAIN_SHARE = 0.5


def suite_limits():
    """ravdo's module that decides whether a run was uncontended."""
    library = str(run.HERE.parent / "framework" / "lib")
    if library not in sys.path:
        sys.path.insert(0, library)
    from ravdo import suite_limits

    return suite_limits


def others_since(before) -> float | None:
    """The share of the CPU time that other programs used since a suite_limits snapshot."""
    limits = suite_limits()
    return limits.others(before, limits.snapshot())


@dataclass(frozen=True)
class Budget:
    processes: dict[str, int]
    test_secs: float
    listed: frozenset[str]


@dataclass(frozen=True)
class Suite:
    """One finished run whose tests all passed."""

    full: bool
    complete: bool
    rows: list[dict]
    processes: int | None
    secs: float
    jobs: int
    others: float | None

    @property
    def tier(self) -> str:
        return "full" if self.full else "fast"


def load(directory: Path) -> Budget | None:
    path = directory / NAME
    if not path.is_file():
        return None
    found = json.loads(path.read_text(encoding="utf-8"))
    return Budget(found["processes"], found["test_secs"], frozenset(found["expensive_tests"]))


def ran(rows: list[dict]) -> Iterator[tuple[str, float, float]]:
    """(test id, wall seconds, CPU seconds) of every test that was not skipped."""
    for row in rows:
        if row.get("test") and row["secs"] is not None:
            yield row["test"], row["secs"], row["cpu"]


def expensive(budget: Budget, rows: list[dict]) -> list[str]:
    return [
        f"expensive test: {name} took {secs:.1f} s and {cpu:.1f} CPU s, "
        f"over the limit of {budget.test_secs} s"
        for name, secs, cpu in ran(rows)
        if max(secs, cpu) > budget.test_secs and name not in budget.listed
    ]


def cheap_again(budget: Budget, rows: list[dict]) -> list[str]:
    return [
        f"expensive test: {name} took {secs:.1f} s and {cpu:.1f} CPU s; take it off the list"
        for name, secs, cpu in ran(rows)
        if name in budget.listed and max(secs, cpu) < budget.test_secs * CHEAP_AGAIN_SHARE
    ]


def too_many_processes(budget: Budget, suite: Suite) -> list[str]:
    limit = budget.processes[suite.tier]
    if not suite.complete or suite.processes is None or suite.processes <= limit:
        return []
    return [
        f"process budget: the run started {suite.processes:,} processes, "
        f"over the {suite.tier} budget of {limit:,}"
    ]


def background_rate() -> float:
    """Processes that start each second now that the suite has ended."""
    before = run.process_count()
    time.sleep(SAMPLE_SECS)
    after = run.process_count()
    return (after - before) / SAMPLE_SECS


def excuse(suite: Suite) -> str | None:
    """Why this run cannot fail; None when it is judged."""
    if not suite.full:
        return "only a full run fails"
    if os.environ.get("COVERAGE_PROCESS_START"):
        return "coverage is being measured"
    limits = suite_limits()
    return limits.excuse(os.environ, suite.jobs, limits.cpu_share.cpus(), suite.others)


def excuse_for_excess(excess: int, secs: float) -> str | None:
    """Why `excess` processes in a run of `secs` seconds are not the suite's; None when they are."""
    rate = background_rate()
    if rate > QUIET_PROCESSES_PER_SECOND and rate * secs >= excess:
        return f"other programs start {rate:,.0f} processes a second"
    return None


def report(findings: list[str], why: str | None) -> bool:
    """Print the findings; True when they fail the run."""
    for text in findings:
        print(f"{text}; not failed: {why}" if why else text)
    return bool(findings) and not why


def judge(budget: Budget, suite: Suite) -> list[str]:
    """Print what the run cost beyond its budget; the names of the budgets that fail it."""
    if suite.complete:
        limit = f"{suite.tier} budget {budget.processes[suite.tier]:,}"
        total = "not available" if suite.processes is None else f"{suite.processes:,}"
        print(f"processes: {total} ({limit})")
    why = excuse(suite)
    if suite.complete and not why:
        for text in cheap_again(budget, suite.rows):
            print(text)
    tests = expensive(budget, suite.rows)
    processes = too_many_processes(budget, suite)
    failed = []
    if report(tests, why):
        failed.append("expensive test")
    if processes and not why:
        why = excuse_for_excess(suite.processes - budget.processes[suite.tier], suite.secs)
    if report(processes, why):
        failed.append("process budget")
    return failed
