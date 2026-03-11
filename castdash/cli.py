"""CLI entry point for castdash."""

import typer
from rich.console import Console

app = typer.Typer(
    name="castdash",
    help="Cast live websites and dashboards to your TV.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def discover():
    """Find Chromecast and DLNA devices on the local network."""
    console.print("[yellow]Scanning network...[/yellow]")


@app.command()
def cast(
    url: str = typer.Argument(..., help="URL to cast to the TV"),
    render: bool = typer.Option(False, "--render", "-r", help="Use headless browser rendering"),
    device: str = typer.Option(None, "--device", "-d", help="Device name or IP"),
):
    """Cast a single URL to the TV."""
    console.print(f"Casting {url} (render={render})")


@app.command()
def rotate(
    config: str = typer.Argument(..., help="Path to dashboards YAML config"),
    device: str = typer.Option(None, "--device", "-d", help="Override device from config"),
):
    """Rotate through dashboards defined in a YAML config."""
    console.print(f"Rotating dashboards from {config}")


@app.command()
def stop():
    """Stop the current cast."""
    console.print("Stopping cast...")


@app.command()
def status():
    """Show what is currently being cast."""
    console.print("No active cast.")


if __name__ == "__main__":
    app()
