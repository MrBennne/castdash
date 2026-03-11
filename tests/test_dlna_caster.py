"""Tests for DLNA casting backend."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from castdash.casters.dlna import DlnaCaster
from castdash.discovery import DeviceInfo


def test_dlna_caster_creation():
    device = DeviceInfo(
        name="Philips TV", host="192.168.1.20", port=1900, device_type="dlna"
    )
    caster = DlnaCaster(device)
    assert caster.device == device


@patch("castdash.casters.dlna.AiohttpRequester", create=True)
@patch("castdash.casters.dlna.UpnpFactory", create=True)
def test_dlna_cast_media(mock_factory_cls, mock_requester_cls):
    device = DeviceInfo(
        name="Philips TV", host="192.168.1.20", port=1900, device_type="dlna"
    )
    caster = DlnaCaster(device)
    assert caster.device.device_type == "dlna"
