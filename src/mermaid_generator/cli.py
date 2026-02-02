from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax

from .ai_client import generate_mermaid
from .config import get_settings
from .config_writer import update_env_value
from .exceptions import MermaidGeneratorError
from .logging import setup_logging, get_logger
from .renderer import render_mermaid

app = typer.Typer(
    name="mermaid-gen",
    help="Generate Mermaid diagrams using AI.",
    add_completion=False,
)
console = Console()

AVAILABLE_THEMES = ["default", "forest", "dark", "neutral", "base"]


@app.command()
def main(
    description: str = typer.Argument(..., help="Description of the diagram"),
    output: Path = typer.Option(
        Path("diagram.png"), "--output", "-o", help="Output file path"
    ),
    preview: bool = typer.Option(
        False, "--preview", "-p", help="Show code before rendering"
    ),
    theme: Optional[str] = typer.Option(
        None,
        "--theme",
        "-t",
        help="Mermaid theme: default, forest, dark, neutral, base",
    ),
    save_theme: bool = typer.Option(
        False, "--save-theme", "-s", help="Save theme to .env as default"
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable debug logging"
    ),
    json_logs: bool = typer.Option(
        False, "--json-logs", help="Output logs in JSON format"
    ),
) -> None:
    setup_logging(json_logs=json_logs, log_level="DEBUG" if verbose else "WARNING")
    log = get_logger(__name__)

    try:
        settings = get_settings()
        current_theme = theme or settings.mermaid_theme

        if theme and theme not in AVAILABLE_THEMES:
            console.print(
                f"[yellow]Warning:[/yellow] Unknown theme '{theme}', using anyway"
            )

        if save_theme and theme:
            if update_env_value("MERMAID_THEME", theme):
                console.print(f"[green]✓[/green] Saved theme '{theme}' to .env")
            else:
                console.print("[yellow]Warning:[/yellow] Could not save theme to .env")

        with console.status("[bold green]Generating diagram..."):
            code = generate_mermaid(description)

        if preview:
            syntax = Syntax(code, "text", theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title="Generated Mermaid Code"))
            if not typer.confirm("Proceed with rendering?"):
                raise typer.Abort()

        with console.status("[bold green]Rendering PNG..."):
            output.parent.mkdir(parents=True, exist_ok=True)
            render_mermaid(code, output, theme=current_theme)

        console.print(f"[green]✓[/green] Diagram saved to {output}")

    except MermaidGeneratorError as e:
        log.error("command_failed", error=str(e))
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1)
    except KeyboardInterrupt:
        log.info("interrupted_by_user")
        console.print("\n[yellow]Interrupted[/yellow]")
        raise typer.Exit(130)


if __name__ == "__main__":
    app()
