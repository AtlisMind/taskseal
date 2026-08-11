from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tomllib

from .errors import NotInitializedError, TaskSealError

CONFIG_NAME = ".taskseal.toml"


@dataclass(frozen=True)
class Config:
    checkpoint_dir: str = ".taskseal/checkpoints"
    include_paths: bool = True
    max_items: int = 20

    @property
    def relative_checkpoint_dir(self) -> Path:
        value = Path(self.checkpoint_dir)
        if value.is_absolute() or ".." in value.parts:
            raise TaskSealError("checkpoint_dir must stay inside the repository")
        return value


DEFAULT_CONFIG = """# TaskSeal project configuration
checkpoint_dir = ".taskseal/checkpoints"
include_paths = true
max_items = 20
"""


def load_config(root: Path) -> Config:
    path = root / CONFIG_NAME
    if not path.is_file():
        raise NotInitializedError(f"TaskSeal is not initialized; run `taskseal init` in {root.name}")
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise TaskSealError(f"cannot read {CONFIG_NAME}: {exc}") from exc
    config = Config(
        checkpoint_dir=str(data.get("checkpoint_dir", Config.checkpoint_dir)),
        include_paths=bool(data.get("include_paths", Config.include_paths)),
        max_items=int(data.get("max_items", Config.max_items)),
    )
    if config.max_items < 1 or config.max_items > 200:
        raise TaskSealError("max_items must be between 1 and 200")
    config.relative_checkpoint_dir
    return config

