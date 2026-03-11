"""YAML config loading and validation for castdash."""

from __future__ import annotations

import yaml
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class DashboardEntry:
    """A single dashboard in the rotation."""

    url: str
    name: str
    mode: Optional[str] = None

    def effective_mode(self, global_mode: str) -> str:
        """Return this dashboard's mode, falling back to global."""
        return self.mode if self.mode is not None else global_mode


@dataclass
class DashboardConfig:
    """Parsed dashboard rotation config."""

    dashboards: list[DashboardEntry]
    device: Optional[str] = None
    interval: int = 30
    mode: str = "auto"


def load_config(path: str) -> DashboardConfig:
    """Load and validate a dashboards YAML config file."""
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(config_path) as f:
        raw = yaml.safe_load(f)

    if not isinstance(raw, dict):
        raise ValueError("Config must be a YAML mapping")

    raw_dashboards = raw.get("dashboards")
    if not raw_dashboards:
        raise ValueError("Config must contain a non-empty 'dashboards' list")

    entries = []
    for i, item in enumerate(raw_dashboards):
        if not isinstance(item, dict) or "url" not in item:
            raise ValueError(f"Dashboard entry {i} must have a 'url' field")
        entries.append(DashboardEntry(
            url=item["url"],
            name=item.get("name", item["url"]),
            mode=item.get("mode"),
        ))

    return DashboardConfig(
        dashboards=entries,
        device=raw.get("device"),
        interval=raw.get("interval", 30),
        mode=raw.get("mode", "auto"),
    )
