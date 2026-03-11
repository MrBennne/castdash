"""Built-in HTTP server that serves rendered screenshots to the TV."""

from __future__ import annotations

import mimetypes
from pathlib import Path
from aiohttp import web


class ImageServer:
    """Serves screenshot images over HTTP for casting to TV."""

    def __init__(self, image_dir: str, port: int = 9876, host: str = "0.0.0.0") -> None:
        self.image_dir = Path(image_dir)
        self.host = host
        self._requested_port = port
        self.port: int = 0
        self._current_file: str | None = None
        self._app = web.Application()
        self._app.router.add_get("/latest", self._handle_latest)
        self._app.router.add_get("/{filename}", self._handle_file)
        self._runner: web.AppRunner | None = None
        self._site: web.TCPSite | None = None

    def set_current(self, filename: str) -> None:
        self._current_file = filename

    async def _handle_file(self, request: web.Request) -> web.Response:
        filename = request.match_info["filename"]
        filepath = self.image_dir / filename

        if not filepath.exists():
            return web.Response(status=404, text="Not found")

        content_type, _ = mimetypes.guess_type(str(filepath))
        content_type = content_type or "application/octet-stream"

        return web.FileResponse(filepath, headers={"Content-Type": content_type})

    async def _handle_latest(self, request: web.Request) -> web.Response:
        if not self._current_file:
            return web.Response(status=404, text="No current screenshot")
        raise web.HTTPFound(f"/{self._current_file}")

    async def start(self) -> None:
        self._runner = web.AppRunner(self._app)
        await self._runner.setup()
        self._site = web.TCPSite(self._runner, self.host, self._requested_port)
        await self._site.start()

        sockets = self._site._server.sockets
        if sockets:
            self.port = sockets[0].getsockname()[1]

    async def stop(self) -> None:
        if self._runner:
            await self._runner.cleanup()

    def get_url(self, filename: str) -> str:
        return f"http://{self.host}:{self.port}/{filename}"
