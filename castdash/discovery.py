"""Device discovery for Chromecast and DLNA devices."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pychromecast


@dataclass
class DeviceInfo:
    """Discovered network casting device."""

    name: str
    host: str
    port: int
    device_type: str
    model: str = ""
    uuid: str = ""

    def __str__(self) -> str:
        return f"{self.name} ({self.device_type} @ {self.host}:{self.port})"


def _discover_chromecasts(timeout: int = 5) -> list[DeviceInfo]:
    """Discover Chromecast devices on the network."""
    chromecasts, browser = pychromecast.get_chromecasts(timeout=timeout)
    browser.stop_discovery()

    devices = []
    for cc in chromecasts:
        devices.append(DeviceInfo(
            name=cc.cast_info.friendly_name,
            host=str(cc.cast_info.host),
            port=cc.cast_info.port,
            device_type="chromecast",
            model=cc.cast_info.model_name,
            uuid=str(cc.cast_info.uuid),
        ))
    return devices


def discover_devices(timeout: int = 5) -> list[DeviceInfo]:
    """Discover all casting devices (Chromecast + DLNA) on the network."""
    devices: list[DeviceInfo] = []
    devices.extend(_discover_chromecasts(timeout=timeout))
    return devices


def find_device(
    devices: list[DeviceInfo], identifier: str
) -> Optional[DeviceInfo]:
    """Find a device by name or IP address."""
    for dev in devices:
        if dev.name == identifier or dev.host == identifier:
            return dev
    return None
