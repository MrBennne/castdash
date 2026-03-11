"""Dashboard rotation scheduler."""

from __future__ import annotations

import re
import signal
import time
import threading
from pathlib import Path
from typing import Any, Callable, Optional

from rich.console import Console

from castdash.casters.base import BaseCaster
from castdash.config import DashboardConfig, DashboardEntry
from castdash.renderers.headless import HeadlessRenderer

console = Console()


class DashboardScheduler:
    """Rotates through dashboards on a timer."""

    def __init__(
        self,
        config: DashboardConfig,
        caster: BaseCaster,
        renderer: Optional[HeadlessRenderer] = None,
        server_url_fn: Optional[Callable[[str], str]] = None,
    ) -> None:
        self.config = config
        self.caster = caster
        self.renderer = renderer
        self.server_url_fn = server_url_fn
        self.current_index: int = 0
        self._running = False
        self._current_dashboard: Optional[DashboardEntry] = None
        self._thread: Optional[threading.Thread] = None

    def _next_dashboard(self) -> DashboardEntry:
        dashboard = self.config.dashboards[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.config.dashboards)
        return dashboard

    def _cast_dashboard(self, dashboard: DashboardEntry) -> None:
        mode = dashboard.effective_mode(self.config.mode)
        safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", dashboard.name)

        if mode == "render":
            if not self.renderer or not self.server_url_fn:
                raise RuntimeError(
                    f"Render mode requested for '{dashboard.name}' but no renderer configured"
                )
            screenshot_path = self.renderer.take_screenshot(dashboard.url, safe_name)
            media_url = self.server_url_fn(screenshot_path.name)
            self.caster.cast_media(media_url, "image/png")
        else:
            self.caster.cast_url(dashboard.url)

        self._current_dashboard = dashboard

    def run(self) -> None:
        self._running = True
        console.print(
            f"[green]Starting rotation: {len(self.config.dashboards)} dashboards, "
            f"{self.config.interval}s interval[/green]"
        )

        try:
            while self._running:
                dashboard = self._next_dashboard()
                console.print(f"  → [cyan]{dashboard.name}[/cyan] ({dashboard.url})")
                try:
                    self._cast_dashboard(dashboard)
                except Exception as e:
                    console.print(f"  [red]Error casting {dashboard.name}: {e}[/red]")

                for _ in range(self.config.interval * 10):
                    if not self._running:
                        break
                    time.sleep(0.1)
        except KeyboardInterrupt:
            pass
        finally:
            self._running = False
            console.print("[yellow]Rotation stopped.[/yellow]")

    def stop(self) -> None:
        self._running = False

    def status(self) -> dict[str, Any]:
        return {
            "running": self._running,
            "current_dashboard": self._current_dashboard.name if self._current_dashboard else None,
            "total_dashboards": len(self.config.dashboards),
            "interval": self.config.interval,
        }
