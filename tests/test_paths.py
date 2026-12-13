"""The sync log must land in the OS temp directory, including on Windows."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import server


class PathTests(unittest.TestCase):
    def test_sync_log_uses_the_system_temp_dir(self) -> None:
        self.assertEqual(server.SYNC_LOG_PATH.parent, Path(tempfile.gettempdir()))
        self.assertEqual(server.SYNC_LOG_PATH.name, "vesper-hub-obsidian-sync.log")


if __name__ == "__main__":
    unittest.main()
