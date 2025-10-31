import typer
from rich.console import Console
from pathlib import Path
from find_empty_folder.core import find_empty_directories, delete_folders
from typing_extensions import Annotated
from typing import List, Optional
import importlib.metadata

__version__ = importlib.metadata.version("find-empty-folder")

app = typer.Typer()
console = Console()

DEFAULT_IGNORE_PATTERNS = [".DS_Store", "Thumbs.db", ".thumbs", "@eaDir", ".synoindex"]

def version_callback(value: bool):
    if value:
        console.print(f"find-empty-folder version: [bold green]{__version__}[/bold green]")
        raise typer.Exit()

@app.command()
def main(
    input_dir: Annotated[Path, typer.Option(
        "--input-dir",
        "-d",
        exists=True,
        file_okay=False,
        dir_okay=True,
        readable=True,
        resolve_path=True,
        help="The directory to search for empty folders.",
    )] = Path("."),
    delete: Annotated[bool, typer.Option(
        "--delete",
        help="Delete the empty folders found.",
        rich_help_panel="Actions"
    )] = False,
    ignore: Annotated[Optional[List[str]], typer.Option(
        "--ignore",
        "-i",
        help="File patterns to ignore. Can be used multiple times.",
        rich_help_panel="Filtering"
    )] = None,
    version: Annotated[Optional[bool], typer.Option(
        "--version",
        help="Show the application's version and exit.",
        callback=version_callback,
        is_eager=True,
    )] = None,
):
    """
    Finds and optionally deletes empty or nearly-empty folders.
    """
    ignore_patterns = ignore if ignore else DEFAULT_IGNORE_PATTERNS

    console.print(f"Searching for empty folders in: [bold cyan]{input_dir}[/bold cyan]")
    console.print(f"Ignoring files matching: [yellow]{', '.join(ignore_patterns)}[/yellow]\n")

    empty_folders = find_empty_directories(input_dir, ignore_patterns=ignore_patterns)

    if not empty_folders:
        console.print("[bold yellow]No empty folders found.[/bold yellow]")
        raise typer.Exit()

    console.print("[bold green]Empty or nearly-empty folders found:[/bold green]")
    for folder in empty_folders:
        console.print(f"- {folder}")

    if delete:
        console.print("\n[bold red]You are about to permanently delete the folders listed above.[/bold red]")
        if typer.confirm("Are you sure?"):
            try:
                delete_folders(empty_folders)
                console.print("\n[bold green]Folders deleted successfully.[/bold green]")
            except Exception as e:
                console.print(f"\n[bold red]An error occurred during deletion: {e}[/bold red]")
                raise typer.Exit(code=1)
        else:
            console.print("Deletion cancelled.")


if __name__ == "__main__":
    app()