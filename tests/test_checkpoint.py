from __future__ import annotations

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from taskseal.checkpoint import create_checkpoint, initialize, load_checkpoint, save_checkpoint, verify_checkpoint
from taskseal.config import load_config
from taskseal.errors import InvalidCheckpointError, NotGitRepositoryError, TaskSealError
from taskseal.git import find_root, read_state


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "core.quotePath=false", *args], cwd=cwd, check=True,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


class RepoCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="taskseal test ")
        self.root = Path(self.temp.name) / "项目 with spaces"
        self.root.mkdir()
        git(self.root, "init", "-b", "main")
        git(self.root, "config", "user.email", "test@example.invalid")
        git(self.root, "config", "user.name", "TaskSeal Test")
        (self.root / "README.md").write_text("fixture\n", encoding="utf-8")
        git(self.root, "add", "README.md")
        git(self.root, "commit", "-m", "fixture")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def init_and_save(self):
        initialize(self.root)
        config = load_config(self.root)
        state = read_state(self.root)
        cp = create_checkpoint(state, config, goal="Ship the fixture", next_action="Run tests", decisions=["Keep stdlib only"])
        save_checkpoint(self.root, config, cp)
        return config, cp

    def test_clean_checkpoint_verifies(self) -> None:
        config, cp = self.init_and_save()
        loaded = load_checkpoint(self.root, config)
        self.assertEqual(cp, loaded)
        self.assertTrue(verify_checkpoint(loaded, read_state(self.root)).valid)

    def test_repeated_save_replaces_current_and_keeps_history(self) -> None:
        config, first = self.init_and_save()
        second = create_checkpoint(read_state(self.root), config, goal="Second", next_action="Continue")
        save_checkpoint(self.root, config, second)
        directory = self.root / config.relative_checkpoint_dir
        self.assertEqual(json.loads((directory / "current.json").read_text(encoding="utf-8"))["id"], second.id)
        self.assertTrue((directory / f"{first.id}.json").exists())
        self.assertTrue((directory / f"{second.id}.json").exists())

    def test_drift_after_commit(self) -> None:
        config, _ = self.init_and_save()
        (self.root / "new.txt").write_text("new", encoding="utf-8")
        git(self.root, "add", "new.txt")
        git(self.root, "commit", "-m", "drift")
        result = verify_checkpoint(load_checkpoint(self.root, config), read_state(self.root))
        self.assertFalse(result.valid)
        self.assertTrue(any("HEAD changed" in item for item in result.differences))

    def test_dirty_paths_detect_unicode(self) -> None:
        initialize(self.root)
        (self.root / "中文 文件.txt").write_text("x", encoding="utf-8")
        state = read_state(self.root)
        self.assertTrue(state.dirty)
        self.assertIn("中文 文件.txt", state.paths)

    def test_corrupt_checkpoint_is_rejected(self) -> None:
        config, _ = self.init_and_save()
        current = self.root / config.relative_checkpoint_dir / "current.json"
        current.write_text("{broken", encoding="utf-8")
        with self.assertRaises(InvalidCheckpointError):
            load_checkpoint(self.root, config)

    def test_init_refuses_overwrite(self) -> None:
        initialize(self.root)
        with self.assertRaises(TaskSealError):
            initialize(self.root)


class NonGitCase(unittest.TestCase):
    def test_non_git_directory_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as value:
            with self.assertRaises(NotGitRepositoryError):
                find_root(Path(value))


if __name__ == "__main__":
    unittest.main()
