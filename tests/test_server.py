"""Tests for the built-in HTTP image server."""

import pytest
import asyncio
import aiohttp
from pathlib import Path
from castdash.server import ImageServer


@pytest.fixture
def tmp_screenshot(tmp_path):
    """Create a fake screenshot file."""
    img = tmp_path / "dash.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
    return img


@pytest.mark.asyncio
async def test_server_starts_and_stops(tmp_path):
    server = ImageServer(image_dir=str(tmp_path), port=0)
    await server.start()
    assert server.port > 0
    await server.stop()


@pytest.mark.asyncio
async def test_server_serves_image(tmp_screenshot):
    server = ImageServer(image_dir=str(tmp_screenshot.parent), port=0)
    await server.start()

    url = f"http://localhost:{server.port}/{tmp_screenshot.name}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            assert resp.status == 200
            assert resp.content_type == "image/png"

    await server.stop()


@pytest.mark.asyncio
async def test_server_returns_404_for_missing(tmp_path):
    server = ImageServer(image_dir=str(tmp_path), port=0)
    await server.start()

    url = f"http://localhost:{server.port}/nonexistent.png"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            assert resp.status == 404

    await server.stop()


@pytest.mark.asyncio
async def test_server_latest_endpoint(tmp_path):
    img = tmp_path / "current.png"
    img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)

    server = ImageServer(image_dir=str(tmp_path), port=0)
    server.set_current("current.png")
    await server.start()

    url = f"http://localhost:{server.port}/latest"
    async with aiohttp.ClientSession() as session:
        async with session.get(url, allow_redirects=False) as resp:
            assert resp.status == 302
            assert "current.png" in resp.headers["Location"]

    await server.stop()
