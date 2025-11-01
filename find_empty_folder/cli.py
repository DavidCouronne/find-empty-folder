import typer
from rich.console import Console
from rich.table import Table
from rich.progress import track
from pathlib import Path
from find_empty_folder.core import (
    find_empty_directories,
    find_empty_directories_detailed,
    delete_folders,
    calculate_total_size,
    format_size,
)
from typing_extensions import Annotated
from typing import List, Optional
import importlib.metadata

__version__ = importlib.metadata.version("find-empty-folder")

app = typer.Typer(
    help="Find and optionally delete empty or nearly-empty folders.", add_completion=False
)
console = Console()

DEFAULT_IGNORE_PATTERNS = [".DS_Store", "Thumbs.db", ".thumbs", "@eaDir", ".synoindex"]


def version_callback(value: bool):
    """Display version information."""
    if value:
        console.print(
            f"[bold cyan]find-empty-folder[/bold cyan] version [bold green]{__version__}[/bold green]"
        )
        raise typer.Exit()


@app.command()
def main(
    input_dir: Annotated[
        Path,
        typer.Option(
            "--input-dir",
            "-d",
            exists=True,
            file_okay=False,
            dir_okay=True,
            readable=True,
            resolve_path=True,
            help="The directory to search for empty folders.",
        ),
    ] = Path("."),
    delete: Annotated[
        bool,
        typer.Option(
            "--delete",
            help="Delete the empty folders found (requires confirmation).",
            rich_help_panel="Actions",
        ),
    ] = False,
    dry_run: Annotated[
        bool,
        typer.Option(
            "--dry-run",
            help="Show what would be deleted without actually deleting.",
            rich_help_panel="Actions",
        ),
    ] = False,
    ignore: Annotated[
        Optional[List[str]],
        typer.Option(
            "--ignore",
            "-i",
            help="File patterns to ignore. Can be used multiple times.",
            rich_help_panel="Filtering",
        ),
    ] = None,
    follow_symlinks: Annotated[
        bool,
        typer.Option(
            "--follow-symlinks",
            help="Follow symbolic links (use with caution).",
            rich_help_panel="Filtering",
        ),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option(
            "--verbose",
            "-v",
            help="Show detailed information and statistics.",
            rich_help_panel="Output",
        ),
    ] = False,
    show_size: Annotated[
        bool,
        typer.Option(
            "--show-size",
            help="Calculate and show total size of folders.",
            rich_help_panel="Output",
        ),
    ] = False,
    version: Annotated[
        Optional[bool],
        typer.Option(
            "--version",
            help="Show the application's version and exit.",
            callback=version_callback,
            is_eager=True,
        ),
    ] = None,
):
    """
    Find and optionally delete empty or nearly-empty folders.

    Examples:

        # Find empty folders in current directory
        $ find-empty-folder

        # Find and delete with confirmation
        $ find-empty-folder --delete

        # Preview what would be deleted
        $ find-empty-folder --dry-run

        # Verbose output with statistics
        $ find-empty-folder --verbose

        # Custom ignore patterns
        $ find-empty-folder --ignore "*.log" --ignore "*.tmp"
    """
    ignore_patterns = ignore if ignore else DEFAULT_IGNORE_PATTERNS

    # Validate conflicting options
    if dry_run and delete:
        console.print(
            "[bold yellow]⚠️  --dry-run and --delete cannot be used together.[/bold yellow]"
        )
        console.print("Using --dry-run mode (no actual deletion).\n")
        delete = False

    # Header
    console.print(f"\n[bold cyan]🔍 Scanning directory:[/bold cyan] {input_dir}")

    if verbose:
        console.print(f"[dim]Ignoring files matching:[/dim] {', '.join(ignore_patterns)}")
        console.print(f"[dim]Follow symlinks:[/dim] {follow_symlinks}")
        console.print()

    # Find empty directories
    if verbose:
        with console.status("[bold green]Scanning directories...") as status:
            result = find_empty_directories_detailed(
                input_dir, ignore_patterns=ignore_patterns, follow_symlinks=follow_symlinks
            )
        empty_folders = result.empty_directories

        # Show statistics
        _display_scan_statistics(result)
    else:
        empty_folders = find_empty_directories(
            input_dir, ignore_patterns=ignore_patterns, follow_symlinks=follow_symlinks
        )

    # Handle no results
    if not empty_folders:
        console.print("\n[bold green]✓[/bold green] No empty folders found.")
        raise typer.Exit()

    # Display results
    console.print(
        f"\n[bold yellow]📁 Found {len(empty_folders)} empty or nearly-empty folder(s):[/bold yellow]\n"
    )

    if verbose:
        _display_folders_table(empty_folders, input_dir, show_size)
    else:
        for folder in empty_folders:
            console.print(f"  • {folder}")

    # Calculate size if requested
    if show_size:
        total_size = calculate_total_size(empty_folders)
        if total_size > 0:
            console.print(f"\n[dim]Total size: {format_size(total_size)}[/dim]")

    # Handle deletion or dry-run
    if dry_run:
        _handle_dry_run(empty_folders)
    elif delete:
        _handle_deletion(empty_folders)
    else:
        console.print(
            f"\n[dim]💡 Tip: Use --delete to remove these folders, or --dry-run to preview.[/dim]"
        )


def _display_scan_statistics(result):
    """Display statistics about the scan operation."""
    console.print("\n[bold]Scan Statistics:[/bold]")
    stats_table = Table(show_header=False, box=None, padding=(0, 2))
    stats_table.add_column("Label", style="cyan")
    stats_table.add_column("Value", style="green")

    stats_table.add_row("Directories scanned:", str(result.total_scanned))
    stats_table.add_row("Empty directories found:", str(len(result.empty_directories)))

    if result.symlinks_skipped > 0:
        stats_table.add_row("Symlinks skipped:", str(result.symlinks_skipped))

    if result.errors:
        stats_table.add_row("Errors encountered:", str(len(result.errors)), style="red")

    console.print(stats_table)

    if result.errors:
        console.print("\n[bold red]Errors:[/bold red]")
        for error in result.errors:
            console.print(f"  • {error}")


def _display_folders_table(folders: List[Path], root: Path, show_size: bool):
    """Display folders in a formatted table."""
    table = Table(title="Empty Folders", show_lines=False)
    table.add_column("Path", style="yellow", no_wrap=False)

    if show_size:
        table.add_column("Size", style="cyan", justify="right")

        for folder in folders:
            try:
                relative = folder.relative_to(root)
            except ValueError:
                relative = folder

            size = calculate_total_size([folder])
            table.add_row(str(relative), format_size(size))
    else:
        for folder in folders:
            try:
                relative = folder.relative_to(root)
            except ValueError:
                relative = folder
            table.add_row(str(relative))

    console.print(table)


def _handle_dry_run(folders: List[Path]):
    """Handle dry-run mode."""
    console.print("\n[bold cyan]🔍 DRY RUN MODE[/bold cyan]")
    console.print("[dim]The following folders would be deleted:[/dim]\n")

    for folder in folders:
        console.print(f"  [red]✗[/red] {folder}")

    total_size = calculate_total_size(folders)
    console.print(f"\n[dim]Total space that would be freed: {format_size(total_size)}[/dim]")
    console.print(
        "\n[bold green]✓[/bold green] Dry run complete. No folders were actually deleted."
    )


def _handle_deletion(folders: List[Path]):
    """Handle actual deletion with confirmation."""
    console.print(
        "\n[bold red]⚠️  WARNING: You are about to permanently delete these folders![/bold red]"
    )
    console.print("[dim]This action cannot be undone.[/dim]\n")

    # Calculate size before deletion
    total_size = calculate_total_size(folders)
    if total_size > 0:
        console.print(f"[dim]Space to be freed: {format_size(total_size)}[/dim]\n")

    # Confirmation prompt
    if not typer.confirm("Are you sure you want to delete these folders?"):
        console.print("\n[yellow]Deletion cancelled.[/yellow]")
        raise typer.Exit()

    # Perform deletion with progress bar
    console.print()
    deleted_folders = []
    errors = []

    for folder in track(folders, description="Deleting folders..."):
        try:
            delete_folders([folder], dry_run=False)
            deleted_folders.append(folder)
        except Exception as e:
            errors.append((folder, str(e)))

    # Summary
    console.print()
    if deleted_folders:
        console.print(
            f"[bold green]✓[/bold green] Successfully deleted {len(deleted_folders)} folder(s)."
        )
        if total_size > 0:
            console.print(f"[dim]Space freed: {format_size(total_size)}[/dim]")

    if errors:
        console.print(f"\n[bold red]✗[/bold red] Failed to delete {len(errors)} folder(s):")
        for folder, error in errors:
            console.print(f"  • {folder}: {error}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
