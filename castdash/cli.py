"""CLI entry point for castdash."""

from __future__ import annotations

import asyncio
import socket
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from castdash.config import load_config
from castdash.discovery import discover_devices, find_device, DeviceInfo
from castdash.casters.chromecast import ChromecastCaster
from castdash.renderers.headless import HeadlessRenderer
from castdash.scheduler import DashboardScheduler
from castdash.server import ImageServer

app = typer.Typer(
    name="castdash",
    help="Cast live websites and dashboards to your TV.",
    no_args_is_help=True,
)
console = Console()

SCREENSHOT_DIR = "/tmp/castdash_screenshots"
SERVER_PORT = 9876


def _get_local_ip() -> str:
    """Get the local IP address of this machine on the LAN."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def _resolve_device(device_name: str | None, timeout: int = 5) -> DeviceInfo:
    """Discover devices and find the specified one, or pick the first."""
    console.print("[yellow]Scanning for devices...[/yellow]")
    devices = discover_devices(timeout=timeout)
    if not devices:
        console.print("[red]No casting devices found on the network.[/red]")
        raise typer.Exit(1)

    if device_name:
        dev = find_device(devices, device_name)
        if not dev:
            console.print(f"[red]Device '{device_name}' not found.[/red]")
            console.print("Available devices:")
            for d in devices:
                console.print(f"  • {d}")
            raise typer.Exit(1)
        return dev

    dev = devices[0]
    console.print(f"Using: [cyan]{dev}[/cyan]")
    return dev


@app.command()
def discover(timeout: int = typer.Option(5, "--timeout", "-t", help="Scan timeout in seconds")):
    """Find Chromecast and DLNA devices on the local network."""
    console.print(f"[yellow]Scanning network ({timeout}s)...[/yellow]")
    devices = discover_devices(timeout=timeout)

    if not devices:
        console.print("[red]No devices found.[/red]")
        return

    table = Table(title=f"Found {len(devices)} device(s)")
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("IP", style="yellow")
    table.add_column("Port")
    table.add_column("Model")

    for dev in devices:
        table.add_row(dev.name, dev.device_type, dev.host, str(dev.port), dev.model)

    console.print(table)


@app.command()
def cast(
    url: str = typer.Argument(..., help="URL to cast to the TV"),
    render: bool = typer.Option(False, "--render", "-r", help="Use headless browser rendering"),
    device: str = typer.Option(None, "--device", "-d", help="Device name or IP"),
):
    """Cast a single URL to the TV."""
    dev = _resolve_device(device)
    caster = ChromecastCaster(dev)
    caster.connect()

    if render:
        console.print(f"[yellow]Rendering {url} with headless browser...[/yellow]")
        renderer = HeadlessRenderer(screenshot_dir=SCREENSHOT_DIR)
        renderer.start()
        screenshot_path = renderer.take_screenshot(url, "cast_single")

        local_ip = _get_local_ip()

        async def _serve_and_cast():
            server = ImageServer(image_dir=SCREENSHOT_DIR, port=SERVER_PORT)
            await server.start()
            media_url = f"http://{local_ip}:{server.port}/{screenshot_path.name}"
            console.print(f"[green]Casting screenshot: {media_url}[/green]")
            caster.cast_media(media_url, "image/png")
            console.print("[green]Casting. Press Ctrl+C to stop.[/green]")
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                pass
            finally:
                await server.stop()
                renderer.stop()
                caster.stop()
                caster.disconnect()

        asyncio.run(_serve_and_cast())
    else:
        console.print(f"[green]Casting URL: {url}[/green]")
        caster.cast_url(url)
        console.print("[green]Casting. Press Ctrl+C to stop.[/green]")
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            caster.stop()
            caster.disconnect()
            console.print("[yellow]Stopped.[/yellow]")


@app.command()
def rotate(
    config: str = typer.Argument(..., help="Path to dashboards YAML config"),
    device: str = typer.Option(None, "--device", "-d", help="Override device from config"),
):
    """Rotate through dashboards defined in a YAML config."""
    cfg = load_config(config)
    device_name = device or cfg.device
    dev = _resolve_device(device_name)
    caster = ChromecastCaster(dev)
    caster.connect()

    needs_renderer = cfg.mode == "render" or any(
        d.mode == "render" for d in cfg.dashboards
    )

    renderer = None
    local_ip = _get_local_ip()

    if needs_renderer or cfg.mode == "auto":
        renderer = HeadlessRenderer(screenshot_dir=SCREENSHOT_DIR)
        renderer.start()

        async def _run_with_server():
            server = ImageServer(image_dir=SCREENSHOT_DIR, port=SERVER_PORT)
            await server.start()

            def server_url_fn(filename: str) -> str:
                return f"http://{local_ip}:{server.port}/{filename}"

            scheduler = DashboardScheduler(
                config=cfg,
                caster=caster,
                renderer=renderer,
                server_url_fn=server_url_fn,
            )
            try:
                scheduler.run()
            finally:
                await server.stop()
                if renderer:
                    renderer.stop()
                caster.stop()
                caster.disconnect()

        asyncio.run(_run_with_server())
    else:
        scheduler = DashboardScheduler(config=cfg, caster=caster)
        try:
            scheduler.run()
        finally:
            caster.stop()
            caster.disconnect()


@app.command()
def stop():
    """Stop the current cast (sends quit to first discovered Chromecast)."""
    dev = _resolve_device(None)
    caster = ChromecastCaster(dev)
    caster.connect()
    caster.stop()
    caster.disconnect()
    console.print("[green]Cast stopped.[/green]")


@app.command()
def status():
    """Show what is currently being cast."""
    console.print("[yellow]Scanning...[/yellow]")
    devices = discover_devices(timeout=3)
    if not devices:
        console.print("[red]No devices found.[/red]")
        return
    for dev in devices:
        console.print(f"[cyan]{dev.name}[/cyan] @ {dev.host}")


if __name__ == "__main__":
    app()
