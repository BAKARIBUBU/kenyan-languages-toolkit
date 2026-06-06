"""Configuration loading for Kenyan Languages Toolkit."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import logging
import os
from typing import Any, Dict, Mapping, Optional

try:  # pragma: no cover - exercised only on Python 3.11+
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - fallback for Python 3.8-3.10
    tomllib = None  # type: ignore[assignment]


@dataclass(frozen=True)
class KLTConfig:
    default_language: str = "swahili"
    data_dir: Optional[Path] = None
    log_level: str = "WARNING"


_CONFIG: Optional[KLTConfig] = None


def _minimal_toml_load(path: Path) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    current: Dict[str, Any] = result

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = result
            for part in line[1:-1].split("."):
                current = current.setdefault(part, {})
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        current[key] = value

    return result


def _read_toml(path: Path) -> Dict[str, Any]:
    if tomllib is not None:
        with path.open("rb") as file_obj:
            return tomllib.load(file_obj)
    return _minimal_toml_load(path)


def _find_config_file(start_path: Optional[Path] = None) -> Optional[Path]:
    current = (start_path or Path.cwd()).resolve()
    if current.is_file():
        current = current.parent

    for directory in (current, *current.parents):
        klt_toml = directory / "klt.toml"
        if klt_toml.exists():
            return klt_toml
        pyproject = directory / "pyproject.toml"
        if pyproject.exists():
            return pyproject
    return None


def _extract_settings(path: Path, data: Mapping[str, Any]) -> Mapping[str, Any]:
    if path.name == "klt.toml":
        return data
    tool = data.get("tool", {})
    if isinstance(tool, Mapping):
        klt = tool.get("klt", {})
        if isinstance(klt, Mapping):
            return klt
    return {}


def _build_config(settings: Mapping[str, Any]) -> KLTConfig:
    default_language = str(settings.get("default_language", "swahili"))
    log_level = str(settings.get("log_level", "WARNING")).upper()
    data_dir_value = settings.get("data_dir")
    data_dir = (
        Path(os.path.expanduser(str(data_dir_value))).resolve()
        if data_dir_value
        else None
    )
    return KLTConfig(
        default_language=default_language,
        data_dir=data_dir,
        log_level=log_level,
    )


def configure_logging(config: KLTConfig) -> None:
    level = getattr(logging, config.log_level, logging.WARNING)
    logging.basicConfig(level=level)
    logging.getLogger("klt").setLevel(level)


def load_config(start_path: Optional[Path] = None) -> KLTConfig:
    config_file = _find_config_file(start_path)
    if config_file is None:
        return KLTConfig()
    settings = _extract_settings(config_file, _read_toml(config_file))
    return _build_config(settings)


def get_config() -> KLTConfig:
    global _CONFIG
    if _CONFIG is None:
        _CONFIG = load_config()
        configure_logging(_CONFIG)
    return _CONFIG


def reload_config(start_path: Optional[Path] = None) -> KLTConfig:
    global _CONFIG
    _CONFIG = load_config(start_path)
    configure_logging(_CONFIG)
    return _CONFIG
