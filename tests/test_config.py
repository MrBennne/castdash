"""Tests for config loading and validation."""

import pytest
import yaml
from pathlib import Path
from castdash.config import DashboardConfig, DashboardEntry, load_config


def test_load_valid_config(tmp_path):
    config_file = tmp_path / "dashboards.yaml"
    config_file.write_text(yaml.dump({
        "device": "Living Room TV",
        "interval": 30,
        "mode": "auto",
        "dashboards": [
            {"url": "https://grafana.local/d/abc", "name": "Metrics"},
            {"url": "http://10.0.0.5:3000/status", "name": "Status", "mode": "render"},
        ],
    }))

    config = load_config(str(config_file))

    assert config.device == "Living Room TV"
    assert config.interval == 30
    assert config.mode == "auto"
    assert len(config.dashboards) == 2
    assert config.dashboards[0].url == "https://grafana.local/d/abc"
    assert config.dashboards[0].name == "Metrics"
    assert config.dashboards[0].mode is None
    assert config.dashboards[1].mode == "render"


def test_load_config_missing_file():
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path.yaml")


def test_load_config_missing_dashboards(tmp_path):
    config_file = tmp_path / "bad.yaml"
    config_file.write_text(yaml.dump({"device": "TV"}))

    with pytest.raises(ValueError, match="dashboards"):
        load_config(str(config_file))


def test_load_config_defaults(tmp_path):
    config_file = tmp_path / "minimal.yaml"
    config_file.write_text(yaml.dump({
        "dashboards": [
            {"url": "http://localhost:3000", "name": "Local"},
        ],
    }))

    config = load_config(str(config_file))

    assert config.device is None
    assert config.interval == 30
    assert config.mode == "auto"


def test_dashboard_entry_requires_url(tmp_path):
    config_file = tmp_path / "no_url.yaml"
    config_file.write_text(yaml.dump({
        "dashboards": [{"name": "No URL"}],
    }))

    with pytest.raises(ValueError, match="url"):
        load_config(str(config_file))


def test_effective_mode_inherits_global():
    entry = DashboardEntry(url="http://x", name="X", mode=None)
    assert entry.effective_mode("render") == "render"
    assert entry.effective_mode("url") == "url"


def test_effective_mode_overrides_global():
    entry = DashboardEntry(url="http://x", name="X", mode="render")
    assert entry.effective_mode("url") == "render"
