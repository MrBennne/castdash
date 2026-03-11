"""Headless browser renderer using Playwright."""

from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright, Playwright, Browser, Page


class HeadlessRenderer:
    """Renders web pages to screenshots using headless Chromium."""

    def __init__(
        self,
        screenshot_dir: str = "/tmp/castdash_screenshots",
        width: int = 1920,
        height: int = 1080,
    ) -> None:
        self.screenshot_dir = Path(screenshot_dir)
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.width = width
        self.height = height
        self._pw_context = None
        self._pw: Playwright | None = None
        self._browser: Browser | None = None
        self._page: Page | None = None

    def start(self) -> None:
        self._pw_context = sync_playwright()
        self._pw = self._pw_context.__enter__()
        self._browser = self._pw.chromium.launch(headless=True)
        self._page = self._browser.new_page(
            viewport={"width": self.width, "height": self.height}
        )

    def take_screenshot(self, url: str, name: str = "screenshot") -> Path:
        if not self._page:
            raise RuntimeError("Renderer not started. Call start() first.")

        self._page.goto(url, wait_until="networkidle")
        screenshot_path = self.screenshot_dir / f"{name}.png"
        self._page.screenshot(path=str(screenshot_path), full_page=False)
        return screenshot_path

    def stop(self) -> None:
        if self._browser:
            self._browser.close()
        if self._pw_context:
            self._pw_context.__exit__(None, None, None)
        self._page = None
        self._browser = None
        self._pw = None
