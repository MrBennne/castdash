"""Tests for the dashboard rotation scheduler."""

import pytest
import time
from unittest.mock import MagicMock, patch, call
from castdash.scheduler import DashboardScheduler
from castdash.config import DashboardConfig, DashboardEntry


@pytest.fixture
def sample_config():
    return DashboardConfig(
        dashboards=[
            DashboardEntry(url="http://dash1.local", name="Dash 1"),
            DashboardEntry(url="http://dash2.local", name="Dash 2"),
            DashboardEntry(url="http://dash3.local", name="Dash 3", mode="render"),
        ],
        device="Test TV",
        interval=1,
        mode="url",
    )


def test_scheduler_creation(sample_config):
    caster = MagicMock()
    scheduler = DashboardScheduler(config=sample_config, caster=caster)
    assert scheduler.current_index == 0


def test_scheduler_next_cycles(sample_config):
    caster = MagicMock()
    scheduler = DashboardScheduler(config=sample_config, caster=caster)

    d1 = scheduler._next_dashboard()
    assert d1.name == "Dash 1"
    d2 = scheduler._next_dashboard()
    assert d2.name == "Dash 2"
    d3 = scheduler._next_dashboard()
    assert d3.name == "Dash 3"
    d4 = scheduler._next_dashboard()
    assert d4.name == "Dash 1"


def test_scheduler_cast_url_mode(sample_config):
    caster = MagicMock()
    scheduler = DashboardScheduler(config=sample_config, caster=caster)

    scheduler._cast_dashboard(sample_config.dashboards[0])

    caster.cast_url.assert_called_once_with("http://dash1.local")


def test_scheduler_cast_render_mode(sample_config):
    caster = MagicMock()
    renderer = MagicMock()
    server_url_fn = MagicMock(return_value="http://192.168.1.5:9876/Dash_3.png")
    from pathlib import Path
    renderer.take_screenshot.return_value = Path("/tmp/Dash_3.png")

    scheduler = DashboardScheduler(
        config=sample_config,
        caster=caster,
        renderer=renderer,
        server_url_fn=server_url_fn,
    )

    scheduler._cast_dashboard(sample_config.dashboards[2])

    renderer.take_screenshot.assert_called_once_with("http://dash3.local", "Dash_3")
    caster.cast_media.assert_called_once_with(
        "http://192.168.1.5:9876/Dash_3.png", "image/png"
    )


def test_scheduler_status(sample_config):
    caster = MagicMock()
    scheduler = DashboardScheduler(config=sample_config, caster=caster)

    status = scheduler.status()
    assert status["running"] is False
    assert status["current_dashboard"] is None
