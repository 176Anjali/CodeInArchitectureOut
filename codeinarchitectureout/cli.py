"""CLI entry point for CodeInArchitectureOut."""

from __future__ import annotations

import shutil
import tempfile
import threading
import webbrowser
from pathlib import Path

import click

from codeinarchitectureout import __version__
from codeinarchitectureout.analyzers import analyze_directory, analyze_github_repo
from codeinarchitectureout.generators import (
    generate_l0_mermaid,
    generate_l1_mermaid,
    generate_l2_mermaid,
    generate_markdown_docs,
)
from codeinarchitectureout.sync import (
    AuthenticationError,
    GitHubSync,
    InvalidRepositoryError,
    PermissionError,
    SyncConfig,
    SyncError,
)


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


@main.group()
def sync() -> None:
    """GitHub Sync commands for pushing architecture documentation."""
    pass


@sync.command("test-connection")
@click.option("--target-repo", required=True, help="Target GitHub repository URL")
@click.option("--token", envvar="GITHUB_TOKEN", help="GitHub Personal Access Token")
@click.option("--branch", default="main", show_default=True, help="Target branch")
def sync_test_connection(target_repo: str, token: str | None, branch: str) -> None:
    """Test GitHub connection and authentication."""
    try:
        config = SyncConfig(
            target_repo_url=target_repo,
            github_token=token,
            branch=branch,
        )
        syncer = GitHubSync(config)
        syncer.test_connection()
        click.echo("✓ Connection test successful")
    except AuthenticationError as exc:
        click.echo(f"✗ Authentication failed: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except PermissionError as exc:
        click.echo(f"✗ Permission denied: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except InvalidRepositoryError as exc:
        click.echo(f"✗ Invalid repository: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except SyncError as exc:
        click.echo(f"✗ Sync error: {exc}", err=True)
        raise click.ClickException(str(exc)) from None


@sync.command("push")
@click.argument("source_dir", default=".", type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path))
@click.option("--target-repo", required=True, help="Target GitHub repository URL")
@click.option("--token", envvar="GITHUB_TOKEN", help="GitHub Personal Access Token")
@click.option("--branch", default="main", show_default=True, help="Target branch")
@click.option("--commit-message", default="chore: sync architecture documentation", show_default=True, help="Commit message")
@click.option("--files", multiple=True, help="Files to sync (glob patterns)")
def sync_push(
    source_dir: Path,
    target_repo: str,
    token: str | None,
    branch: str,
    commit_message: str,
    files: tuple[str, ...],
) -> None:
    """Generate architecture docs and push to external GitHub repository."""
    try:
        click.echo(f"Analyzing {source_dir}...")
        model = analyze_directory(source_dir)

        click.echo("Generating architecture documentation...")
        output_dir = Path(tempfile.mkdtemp(prefix="ciao_output_"))
        try:
            md = generate_markdown_docs(model)
            (output_dir / "ARCHITECTURE.md").write_text(md, encoding="utf-8")

            l0 = generate_l0_mermaid(model)
            (output_dir / "architecture-l0.mmd").write_text(l0, encoding="utf-8")

            l1 = generate_l1_mermaid(model)
            (output_dir / "architecture-l1.mmd").write_text(l1, encoding="utf-8")

            for mod in model.modules:
                l2 = generate_l2_mermaid(model, mod.name)
                (output_dir / f"architecture-l2-{mod.name}.mmd").write_text(l2, encoding="utf-8")

            click.echo(f"Generated docs in {output_dir}")

            config = SyncConfig(
                target_repo_url=target_repo,
                github_token=token,
                branch=branch,
                commit_message=commit_message,
                files_to_sync=list(files) if files else None,
            )
            syncer = GitHubSync(config)
            result = syncer.sync(output_dir)

            if result:
                click.echo("✓ Successfully pushed architecture documentation")
            else:
                click.echo("✓ No changes to sync")

        finally:
            shutil.rmtree(output_dir, ignore_errors=True)

    except AuthenticationError as exc:
        click.echo(f"✗ Authentication failed: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except PermissionError as exc:
        click.echo(f"✗ Permission denied: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except InvalidRepositoryError as exc:
        click.echo(f"✗ Invalid repository: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except SyncError as exc:
        click.echo(f"✗ Sync error: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
    except Exception as exc:
        click.echo(f"✗ Unexpected error: {exc}", err=True)
        raise click.ClickException(str(exc)) from None
