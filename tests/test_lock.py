"""The work-status lock uses a temp file here, not the real state file."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib import work_status


class LockTests(unittest.TestCase):
    def test_lock_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            lock_path = Path(raw) / "work.lock"
            previous = work_status.LOCK_PATH
            work_status.LOCK_PATH = lock_path
            try:
                with work_status._lock() as handle:
                    self.assertFalse(handle.closed)
                self.assertTrue(lock_path.is_file())
            finally:
                work_status.LOCK_PATH = previous


if __name__ == "__main__":
    unittest.main()
