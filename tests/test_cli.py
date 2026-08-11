from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CliIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="taskseal cli ")
        self.root = Path(self.temp.name) / "空 repo"
        self.root.mkdir()
        self.env = os.environ.copy()
        self.env["PYTHONUTF8"] = "1"
        source = str(Path(__file__).parents[1] / "src")
        self.env["PYTHONPATH"] = source + os.pathsep + self.env.get("PYTHONPATH", "")
        self.run_git("init", "-b", "main")
        self.run_git("config", "user.email", "test@example.invalid")
        self.run_git("config", "user.name", "TaskSeal Test")
        (self.root / "a.txt").write_text("a", encoding="utf-8")
        self.run_git("add", "a.txt")
        self.run_git("commit", "-m", "initial")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_git(self, *args: str) -> None:
        subprocess.run(
            ["git", "-c", "core.quotePath=false", *args], cwd=self.root, check=True,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def run_cli(self, *args: str):
        return subprocess.run(
            [sys.executable, "-m", "taskseal.cli", *args], cwd=self.root, env=self.env,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    def test_first_run_save_show_verify_export(self) -> None:
        self.assertEqual(self.run_cli("init").returncode, 0)
        saved = self.run_cli("save", "--goal", "完成 中文 MVP", "--next", "run tests", "--evidence", "unit tests pending")
        self.assertEqual(saved.returncode, 0, saved.stderr)
        shown = self.run_cli("show")
        self.assertIn("完成 中文 MVP", shown.stdout)
        verified = self.run_cli("verify")
        self.assertEqual(verified.returncode, 0, verified.stderr)
        exported = self.run_cli("export")
        self.assertEqual(exported.returncode, 0, exported.stderr)
        self.assertTrue((self.root / "TASKSEAL_HANDOFF.md").is_file())

    def test_error_arguments(self) -> None:
        self.assertNotEqual(self.run_cli("save").returncode, 0)

    def test_drift_exit_code(self) -> None:
        self.run_cli("init")
        self.run_cli("save", "--goal", "g", "--next", "n")
        (self.root / "dirty.txt").write_text("dirty", encoding="utf-8")
        result = self.run_cli("verify")
        self.assertEqual(result.returncode, 3)
        self.assertIn("DRIFT", result.stdout)


if __name__ == "__main__":
    unittest.main()
