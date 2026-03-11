"""Chromecast casting backend using pychromecast."""

from __future__ import annotations

import pychromecast
from uuid import UUID

from castdash.casters.base import BaseCaster
from castdash.discovery import DeviceInfo


class ChromecastCaster(BaseCaster):
    """Cast to a Chromecast device."""

    def __init__(self, device: DeviceInfo) -> None:
        self.device = device
        self._cc = None
        self._browser = None

    def connect(self) -> None:
        chromecasts, self._browser = pychromecast.get_listed_chromecasts(
            friendly_names=[self.device.name]
        )
        if not chromecasts:
            raise ConnectionError(f"Could not find Chromecast: {self.device.name}")
        self._cc = chromecasts[0]
        self._cc.wait()

    def cast_url(self, url: str) -> None:
        if not self._cc:
            raise RuntimeError("Not connected. Call connect() first.")
        mc = self._cc.media_controller
        mc.play_media(url, "text/html")
        mc.block_until_active()

    def cast_media(self, media_url: str, content_type: str) -> None:
        if not self._cc:
            raise RuntimeError("Not connected. Call connect() first.")
        mc = self._cc.media_controller
        mc.play_media(media_url, content_type)

    def stop(self) -> None:
        if self._cc:
            self._cc.quit_app()

    def disconnect(self) -> None:
        if self._browser:
            self._browser.stop_discovery()
        self._cc = None
        self._browser = None
