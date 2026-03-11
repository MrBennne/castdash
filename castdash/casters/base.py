"""Abstract base class for casting backends."""

from __future__ import annotations

from abc import ABC, abstractmethod
from castdash.discovery import DeviceInfo


class BaseCaster(ABC):
    """Base class for all casting backends."""

    @abstractmethod
    def connect(self) -> None:
        ...

    @abstractmethod
    def cast_url(self, url: str) -> None:
        ...

    @abstractmethod
    def cast_media(self, media_url: str, content_type: str) -> None:
        ...

    @abstractmethod
    def stop(self) -> None:
        ...

    @abstractmethod
    def disconnect(self) -> None:
        ...
