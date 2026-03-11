"""Tests for CLI commands."""

import pytest
from typer.testing import CliRunner
from unittest.mock import patch, MagicMock
from castdash.cli import app

runner = CliRunner()


def test_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "discover" in result.output
    assert "cast" in result.output
    assert "rotate" in result.output


@patch("castdash.cli.discover_devices")
def test_discover_no_devices(mock_discover):
    mock_discover.return_value = []
    result = runner.invoke(app, ["discover"])
    assert result.exit_code == 0
    assert "No devices" in result.output or "0" in result.output


@patch("castdash.cli.discover_devices")
def test_discover_lists_devices(mock_discover):
    from castdash.discovery import DeviceInfo
    mock_discover.return_value = [
        DeviceInfo(name="My CC", host="192.168.1.10", port=8009, device_type="chromecast"),
    ]
    result = runner.invoke(app, ["discover"])
    assert result.exit_code == 0
    assert "My CC" in result.output


def test_cast_requires_url():
    result = runner.invoke(app, ["cast"])
    assert result.exit_code != 0


def test_rotate_requires_config():
    result = runner.invoke(app, ["rotate"])
    assert result.exit_code != 0
