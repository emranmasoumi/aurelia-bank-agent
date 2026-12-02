from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml


BACKEND_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = BACKEND_DIR / "config" / "config.yaml"


@lru_cache(maxsize=1)
def load_config() -> dict[str, Any]:
    """Load the central YAML configuration."""

    if not CONFIG_PATH.is_file():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("The YAML configuration must contain a mapping.")

    return config


def get_config_section(section: str) -> dict[str, Any]:
    """Return a validated configuration section."""

    config = load_config()
    value = config.get(section)

    if not isinstance(value, dict):
        raise KeyError(
            f"Configuration section '{section}' is missing or invalid."
        )

    return value
