from pathlib import Path
from typing import Any

import yaml

from .paths import config_path


def load_yaml(path: str | Path) -> tuple[Path, dict[str, Any]]:
    resolved = config_path(path)
    if not resolved.is_file():
        raise FileNotFoundError(f"Configuration file not found: {resolved}")

    with resolved.open("r", encoding="utf-8") as file:
        content = yaml.safe_load(file) or {}

    if not isinstance(content, dict):
        raise ValueError(f"Configuration must contain a mapping: {resolved}")
    return resolved, content
