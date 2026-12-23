"""Test support: put the framework's library on sys.path."""

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "framework" / "lib"))
# A redirected telemetry store would be shared by every test project.
os.environ.pop("RAVDO_TELEMETRY_DIR", None)
# A test project's check must not count the real checks on this machine, or they it (RV-338).
# A test that clears RAVDO_* for a real CLI adds SHARE_OFF back.
SHARE_OFF = {"RAVDO_CPU_DIR": "off"}
os.environ.update(SHARE_OFF)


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
