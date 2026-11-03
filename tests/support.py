"""Test support: put the framework's library on sys.path."""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "framework" / "lib"))


def slow(obj):
    """Mark a test or class as full-only: skipped unless RAVDO_FULL is set (`test --full`)."""
    import os
    import unittest

    return unittest.skipUnless(os.environ.get("RAVDO_FULL"), "slow: runs under test --full")(obj)
