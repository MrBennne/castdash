"""Tests for headless browser renderer."""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from pathlib import Path
from castdash.renderers.headless import HeadlessRenderer


def test_renderer_creation(tmp_path):
    renderer = HeadlessRenderer(screenshot_dir=str(tmp_path))
    assert renderer.screenshot_dir == Path(tmp_path)


@patch("castdash.renderers.headless.sync_playwright")
def test_renderer_take_screenshot(mock_pw_ctx, tmp_path):
    mock_pw = MagicMock()
    mock_pw_ctx.return_value.__enter__ = MagicMock(return_value=mock_pw)
    mock_pw_ctx.return_value.__exit__ = MagicMock(return_value=False)

    mock_browser = MagicMock()
    mock_pw.chromium.launch.return_value = mock_browser
    mock_page = MagicMock()
    mock_browser.new_page.return_value = mock_page

    renderer = HeadlessRenderer(screenshot_dir=str(tmp_path))
    renderer.start()
    path = renderer.take_screenshot("https://example.com/dash", "test_dash")

    mock_page.goto.assert_called_once_with("https://example.com/dash", wait_until="networkidle")
    mock_page.screenshot.assert_called_once()
    assert "test_dash" in str(path)


@patch("castdash.renderers.headless.sync_playwright")
def test_renderer_stop(mock_pw_ctx, tmp_path):
    mock_pw = MagicMock()
    mock_pw_ctx.return_value.__enter__ = MagicMock(return_value=mock_pw)
    mock_pw_ctx.return_value.__exit__ = MagicMock(return_value=False)

    mock_browser = MagicMock()
    mock_pw.chromium.launch.return_value = mock_browser

    renderer = HeadlessRenderer(screenshot_dir=str(tmp_path))
    renderer.start()
    renderer.stop()

    mock_browser.close.assert_called_once()
