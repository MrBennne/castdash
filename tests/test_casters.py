"""Tests for casting backends."""

import pytest
from unittest.mock import patch, MagicMock, PropertyMock
from castdash.casters.base import BaseCaster
from castdash.casters.chromecast import ChromecastCaster
from castdash.discovery import DeviceInfo


def test_base_caster_is_abstract():
    with pytest.raises(TypeError):
        BaseCaster()


def test_chromecast_caster_creation():
    device = DeviceInfo(
        name="Test CC", host="192.168.1.10", port=8009, device_type="chromecast"
    )
    caster = ChromecastCaster(device)
    assert caster.device == device


@patch("castdash.casters.chromecast.pychromecast")
def test_chromecast_cast_url(mock_pycc):
    device = DeviceInfo(
        name="Test CC", host="192.168.1.10", port=8009,
        device_type="chromecast", uuid="test-uuid"
    )
    mock_cc = MagicMock()
    mock_browser = MagicMock()
    mock_pycc.get_listed_chromecasts.return_value = ([mock_cc], mock_browser)
    mock_cc.socket_client = MagicMock()
    mock_mc = MagicMock()
    mock_cc.media_controller = mock_mc

    caster = ChromecastCaster(device)
    caster.connect()
    caster.cast_url("https://example.com/dashboard")

    mock_mc.play_media.assert_called_once()
    call_args = mock_mc.play_media.call_args
    assert "https://example.com/dashboard" in str(call_args)


@patch("castdash.casters.chromecast.pychromecast")
def test_chromecast_cast_media(mock_pycc):
    device = DeviceInfo(
        name="Test CC", host="192.168.1.10", port=8009,
        device_type="chromecast", uuid="test-uuid"
    )
    mock_cc = MagicMock()
    mock_browser = MagicMock()
    mock_pycc.get_listed_chromecasts.return_value = ([mock_cc], mock_browser)
    mock_cc.socket_client = MagicMock()
    mock_mc = MagicMock()
    mock_cc.media_controller = mock_mc

    caster = ChromecastCaster(device)
    caster.connect()
    caster.cast_media("http://192.168.1.5:9876/screenshot.png", "image/png")

    mock_mc.play_media.assert_called_once_with(
        "http://192.168.1.5:9876/screenshot.png", "image/png"
    )


@patch("castdash.casters.chromecast.pychromecast")
def test_chromecast_stop(mock_pycc):
    device = DeviceInfo(
        name="Test CC", host="192.168.1.10", port=8009,
        device_type="chromecast", uuid="test-uuid"
    )
    mock_cc = MagicMock()
    mock_browser = MagicMock()
    mock_pycc.get_listed_chromecasts.return_value = ([mock_cc], mock_browser)
    mock_cc.socket_client = MagicMock()

    caster = ChromecastCaster(device)
    caster.connect()
    caster.stop()

    mock_cc.quit_app.assert_called_once()
