from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from typing import Any
import uuid

from .config import Config
from .errors import InvalidCheckpointError, TaskSealError
from .git import GitState

SCHEMA_VERSION = 1


@dataclass(frozen=True)
class RepoSnapshot:
    name: str
    branch: str
    head: str
    dirty: bool
    paths: tuple[str, ...]


@dataclass(frozen=True)
class Checkpoint:
    schema_version: int
    id: str
    created_at: str
    status: str
    goal: str
    next_action: str
    decisions: tuple[str, ...]
    blockers: tuple[str, ...]
    evidence: tuple[str, ...]
    repository: RepoSnapshot


@dataclass(frozen=True)
class Verification:
    valid: bool
    differences: tuple[str, ...]


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        temp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


def initialize(root: Path, force: bool = False) -> tuple[Path, Path]:
    from .config import CONFIG_NAME, DEFAULT_CONFIG

    config_path = root / CONFIG_NAME
    ignore_path = root / ".taskseal" / ".gitignore"
    if config_path.exists() and not force:
        raise TaskSealError(f"{CONFIG_NAME} already exists (use --force to replace it)")
    _atomic_write(config_path, DEFAULT_CONFIG)
    _atomic_write(ignore_path, "*\n!.gitignore\n")
    return config_path, ignore_path


def create_checkpoint(
    state: GitState,
    config: Config,
    *,
    goal: str,
    next_action: str,
    status: str = "active",
    decisions: list[str] | None = None,
    blockers: list[str] | None = None,
    evidence: list[str] | None = None,
) -> Checkpoint:
    if not goal.strip() or not next_action.strip():
        raise TaskSealError("--goal and --next are required and cannot be empty")
    if status not in {"active", "blocked", "ready-for-review"}:
        raise TaskSealError("status must be active, blocked, or ready-for-review")

    def limited(items: list[str] | None) -> tuple[str, ...]:
        values = tuple(item.strip() for item in (items or []) if item.strip())
        if len(values) > config.max_items:
            raise TaskSealError(f"too many repeated items; configured maximum is {config.max_items}")
        return values

    now = datetime.now(timezone.utc)
    return Checkpoint(
        schema_version=SCHEMA_VERSION,
        id=f"{now.strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}",
        created_at=now.isoformat().replace("+00:00", "Z"),
        status=status,
        goal=goal.strip(),
        next_action=next_action.strip(),
        decisions=limited(decisions),
        blockers=limited(blockers),
        evidence=limited(evidence),
        repository=RepoSnapshot(
            name=state.root.name,
            branch=state.branch,
            head=state.head,
            dirty=state.dirty,
            paths=state.paths if config.include_paths else (),
        ),
    )


def save_checkpoint(root: Path, config: Config, checkpoint: Checkpoint) -> Path:
    directory = root / config.relative_checkpoint_dir
    payload = json.dumps(asdict(checkpoint), ensure_ascii=False, indent=2) + "\n"
    history = directory / f"{checkpoint.id}.json"
    current = directory / "current.json"
    _atomic_write(history, payload)
    _atomic_write(current, payload)
    return current


def _expect_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str):
        raise InvalidCheckpointError(f"checkpoint field {key!r} must be text")
    return value


def load_checkpoint(root: Path, config: Config) -> Checkpoint:
    path = root / config.relative_checkpoint_dir / "current.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise InvalidCheckpointError("no current checkpoint; run `taskseal save` first") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise InvalidCheckpointError(f"cannot read current checkpoint: {exc}") from exc
    try:
        repository = data["repository"]
        if data.get("schema_version") != SCHEMA_VERSION or not isinstance(repository, dict):
            raise InvalidCheckpointError("unsupported or malformed checkpoint schema")
        return Checkpoint(
            schema_version=SCHEMA_VERSION,
            id=_expect_text(data, "id"), created_at=_expect_text(data, "created_at"),
            status=_expect_text(data, "status"), goal=_expect_text(data, "goal"),
            next_action=_expect_text(data, "next_action"),
            decisions=tuple(str(x) for x in data.get("decisions", [])),
            blockers=tuple(str(x) for x in data.get("blockers", [])),
            evidence=tuple(str(x) for x in data.get("evidence", [])),
            repository=RepoSnapshot(
                name=str(repository["name"]), branch=str(repository["branch"]),
                head=str(repository["head"]), dirty=bool(repository["dirty"]),
                paths=tuple(str(x) for x in repository.get("paths", [])),
            ),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise InvalidCheckpointError(f"malformed checkpoint: {exc}") from exc


def verify_checkpoint(checkpoint: Checkpoint, state: GitState) -> Verification:
    differences: list[str] = []
    if checkpoint.repository.name != state.root.name:
        differences.append(f"repository name changed: {checkpoint.repository.name} -> {state.root.name}")
    if checkpoint.repository.branch != state.branch:
        differences.append(f"branch changed: {checkpoint.repository.branch} -> {state.branch}")
    if checkpoint.repository.head != state.head:
        differences.append(f"HEAD changed: {checkpoint.repository.head[:12]} -> {state.head[:12]}")
    if checkpoint.repository.dirty != state.dirty:
        differences.append(f"dirty state changed: {checkpoint.repository.dirty} -> {state.dirty}")
    if checkpoint.repository.paths and tuple(sorted(checkpoint.repository.paths)) != state.paths:
        differences.append("changed-path set differs from checkpoint")
    return Verification(not differences, tuple(differences))


def render_markdown(checkpoint: Checkpoint, verification: Verification | None = None) -> str:
    def bullets(items: tuple[str, ...]) -> str:
        return "\n".join(f"- {item}" for item in items) if items else "- None"

    verdict = "Not verified"
    if verification:
        verdict = "Valid for the current workspace" if verification.valid else "Drift detected"
    changed = bullets(checkpoint.repository.paths)
    differences = bullets(verification.differences) if verification else "- Run `taskseal verify`"
    return f"""# TaskSeal handoff

Checkpoint: `{checkpoint.id}`  
Created: {checkpoint.created_at}  
Status: **{checkpoint.status}**  
Verification: **{verdict}**

## Goal

{checkpoint.goal}

## Next action

{checkpoint.next_action}

## Decisions

{bullets(checkpoint.decisions)}

## Blockers

{bullets(checkpoint.blockers)}

## Evidence

{bullets(checkpoint.evidence)}

## Git snapshot

- Repository: `{checkpoint.repository.name}`
- Branch: `{checkpoint.repository.branch}`
- HEAD: `{checkpoint.repository.head}`
- Dirty: `{str(checkpoint.repository.dirty).lower()}`
- Changed paths:
{changed}

## Verification differences

{differences}
"""


def export_markdown(path: Path, markdown: str) -> None:
    if path.exists() and path.is_dir():
        raise TaskSealError(f"output path is a directory: {path}")
    _atomic_write(path, markdown)

