"""CLI entry point for CodeInArchitectureOut."""

from __future__ import annotations

import threading
import webbrowser
from pathlib import Path

import click

from codeinarchitectureout import __version__
from codeinarchitectureout.analyzers import analyze_directory, analyze_github_repo
from codeinarchitectureout.generators import generate_markdown_docs


@click.group(help="CodeInArchitectureOut — Independent software architecture analysis.")
@click.version_option(version=__version__, prog_name="codeinarchitectureout")
def main() -> None:
    """Root CLI group."""


@main.command()
def info() -> None:
    """Show package status."""
    click.echo(f"CodeInArchitectureOut v{__version__} (independent package)")


@main.command()
@click.argument("target", default=".")
@click.option("--output", "-o", default="ARCHITECTURE.md", help="Output Markdown documentation path")
def analyze(target: str, output: str) -> None:
    """Analyze a local folder or public GitHub repository and write ARCHITECTURE.md."""
    p = Path(target)
    model = analyze_directory(p) if p.exists() and p.is_dir() else analyze_github_repo(target)
    md = generate_markdown_docs(model)
    Path(output).write_text(md, encoding="utf-8")
    click.echo(f"Analyzed {model.project_name}: {len(model.modules)} modules, {model.total_files} files -> {output}")


@main.command()
@click.option("--host", default="127.0.0.1", show_default=True)
@click.option("--port", "-p", default=8765, show_default=True)
def serve(host: str, port: int) -> None:
    """Launch the independent Cobalt & Electric Orange Web UI."""
    from codeinarchitectureout.web import create_app

    url = f"http://{host}:{port}/"
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    create_app().run(host=host, port=port, debug=False)
