"""Test support: put the framework's library on sys.path."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "framework" / "lib"))


def slow(obj):
    """Mark a test or class as full-only: skipped unless RAVDO_FULL is set (`test --full`)."""
    import os
    import unittest

    return unittest.skipUnless(os.environ.get("RAVDO_FULL"), "slow: runs under test --full")(obj)


def mkdtemp(**kwargs) -> Path:
    """A fresh temp directory (a Path) that is removed when the test module finishes."""
    path = Path(tempfile.mkdtemp(**kwargs))
    unittest.addModuleCleanup(shutil.rmtree, path, True)
    return path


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
