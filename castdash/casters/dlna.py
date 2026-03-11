"""DLNA/UPnP casting backend."""

from __future__ import annotations

import asyncio
from castdash.casters.base import BaseCaster
from castdash.discovery import DeviceInfo

try:
    from async_upnp_client.aiohttp import AiohttpRequester
    from async_upnp_client.client_factory import UpnpFactory
    HAS_DLNA = True
except ImportError:
    HAS_DLNA = False


class DlnaCaster(BaseCaster):
    """Cast to a DLNA/UPnP device (e.g., Philips TV native)."""

    def __init__(self, device: DeviceInfo) -> None:
        self.device = device
        self._service = None

    def connect(self) -> None:
        if not HAS_DLNA:
            raise ImportError("async-upnp-client required for DLNA casting")

    def cast_url(self, url: str) -> None:
        raise NotImplementedError("DLNA does not support direct URL casting. Use render mode.")

    def cast_media(self, media_url: str, content_type: str) -> None:
        raise NotImplementedError("DLNA media casting — coming soon")

    def stop(self) -> None:
        pass

    def disconnect(self) -> None:
        self._service = None
