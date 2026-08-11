from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess

from .errors import NotGitRepositoryError, TaskSealError


@dataclass(frozen=True)
class GitState:
    root: Path
    branch: str
    head: str
    dirty: bool
    paths: tuple[str, ...]


def _git(cwd: Path, *args: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-c", "core.quotePath=false", *args], cwd=cwd, text=True,
            encoding="utf-8", errors="replace",
            capture_output=True, check=False,
        )
    except FileNotFoundError as exc:
        raise TaskSealError("Git is required but was not found on PATH") from exc
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "Git command failed"
        raise NotGitRepositoryError(detail)
    return result.stdout.strip()


def find_root(cwd: Path) -> Path:
    raw = _git(cwd, "rev-parse", "--show-toplevel")
    return Path(raw).resolve()


def read_state(cwd: Path, include_paths: bool = True) -> GitState:
    root = find_root(cwd)
    head = _git(root, "rev-parse", "HEAD")
    branch = _git(root, "branch", "--show-current") or "(detached)"
    status = _git(root, "status", "--porcelain=v1", "--untracked-files=all")
    paths: list[str] = []
    if include_paths:
        for line in status.splitlines():
            if len(line) < 4:
                continue
            path = line[3:]
            if " -> " in path:
                path = path.split(" -> ", 1)[1]
            paths.append(path.strip('"'))
    return GitState(root, branch, head, bool(status), tuple(sorted(set(paths))))
