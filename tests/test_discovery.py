"""Tests for device discovery (Chromecast + DLNA)."""

import pytest
from unittest.mock import patch, MagicMock
from castdash.discovery import discover_devices, DeviceInfo


def test_device_info_creation():
    dev = DeviceInfo(
        name="Living Room TV",
        host="192.168.1.100",
        port=8009,
        device_type="chromecast",
    )
    assert dev.name == "Living Room TV"
    assert dev.device_type == "chromecast"
    assert str(dev) == "Living Room TV (chromecast @ 192.168.1.100:8009)"


@patch("castdash.discovery._discover_chromecasts")
def test_discover_finds_chromecasts(mock_cc):
    mock_cc.return_value = [
        DeviceInfo(name="Chromecast", host="192.168.1.10", port=8009, device_type="chromecast"),
    ]

    devices = discover_devices(timeout=2)

    assert len(devices) >= 1
    assert devices[0].device_type == "chromecast"


@patch("castdash.discovery._discover_chromecasts")
def test_discover_returns_empty_when_none_found(mock_cc):
    mock_cc.return_value = []

    devices = discover_devices(timeout=1)

    assert devices == []


def test_find_device_by_name():
    from castdash.discovery import find_device
    devices = [
        DeviceInfo(name="Kitchen", host="192.168.1.10", port=8009, device_type="chromecast"),
        DeviceInfo(name="Living Room TV", host="192.168.1.20", port=8009, device_type="chromecast"),
    ]

    found = find_device(devices, "Living Room TV")
    assert found is not None
    assert found.host == "192.168.1.20"


def test_find_device_by_ip():
    from castdash.discovery import find_device
    devices = [
        DeviceInfo(name="Kitchen", host="192.168.1.10", port=8009, device_type="chromecast"),
    ]

    found = find_device(devices, "192.168.1.10")
    assert found is not None
    assert found.name == "Kitchen"


def test_find_device_returns_none_for_missing():
    from castdash.discovery import find_device
    devices = [
        DeviceInfo(name="Kitchen", host="192.168.1.10", port=8009, device_type="chromecast"),
    ]

    found = find_device(devices, "Nonexistent")
    assert found is None
