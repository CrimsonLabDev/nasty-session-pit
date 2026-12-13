"""Opening a note must use the shell on Windows and stay quiet in tests."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib.launcher import LaunchResult, open_obsidian_note
import lib.launcher as launcher


class OpenNoteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.note = Path(self.tmp.name) / "note.md"
        self.note.write_text("hello\n", encoding="utf-8")
        self.no_cli = mock.patch.object(launcher, "_open_via_cli", return_value=None)
        self.no_raise = mock.patch.object(launcher, "_raise_obsidian_window")
        self.no_cli.start()
        self.no_raise.start()

    def tearDown(self) -> None:
        self.no_raise.stop()
        self.no_cli.stop()
        self.tmp.cleanup()

    def test_windows_hands_the_link_to_the_shell(self) -> None:
        with mock.patch.object(launcher.sys, "platform", "win32"):
            with mock.patch.object(launcher.os, "startfile", create=True) as start:
                result = open_obsidian_note(str(self.note))
        self.assertTrue(result.ok)
        start.assert_called_once()
        link = start.call_args.args[0]
        self.assertTrue(link.startswith("obsidian://open?path="))

    def test_windows_reports_a_shell_failure(self) -> None:
        with mock.patch.object(launcher.sys, "platform", "win32"):
            with mock.patch.object(
                launcher.os,
                "startfile",
                create=True,
                side_effect=OSError("no handler"),
            ):
                result = open_obsidian_note(str(self.note))
        self.assertFalse(result.ok)
        self.assertIn("no handler", result.message)

    def test_macos_uses_open(self) -> None:
        completed = subprocess.CompletedProcess(["open"], 0, "", "")
        with mock.patch.object(launcher.sys, "platform", "darwin"):
            with mock.patch.object(launcher, "_run", return_value=completed) as run:
                result = open_obsidian_note(str(self.note))
        self.assertTrue(result.ok)
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[0], "open")
        self.assertTrue(cmd[1].startswith("obsidian://open?path="))

    def test_linux_still_uses_xdg_open(self) -> None:
        completed = subprocess.CompletedProcess(["xdg-open"], 0, "", "")
        def which(name: str) -> str | None:
            if name == "xdg-open":
                return "/usr/bin/xdg-open"
            return None

        with mock.patch.object(launcher.sys, "platform", "linux"):
            with mock.patch.object(launcher.shutil, "which", side_effect=which):
                with mock.patch.object(launcher, "_run", return_value=completed) as run:
                    result = open_obsidian_note(str(self.note))
        self.assertIsInstance(result, LaunchResult)
        self.assertTrue(result.ok)
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[0], "/usr/bin/xdg-open")
        self.assertTrue(cmd[1].startswith("obsidian://"))


if __name__ == "__main__":
    unittest.main()
