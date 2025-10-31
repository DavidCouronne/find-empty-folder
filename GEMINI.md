# Gemini Project Context: find-empty-folder

## Project Overview

This project contains a Python CLI tool named `find-empty-folder`. Its purpose is to recursively find and optionally delete empty or "nearly-empty" folders within a specified directory. A "nearly-empty" folder is one that contains only files matching a configurable ignore list (e.g., `.DS_Store`, `Thumbs.db`).

The tool is built using modern Python libraries:
- **Typer:** For creating a clean, modern command-line interface with features like type hints, automatic help generation, and rich formatting.
- **Rich:** For beautiful and informative console output, including colors and styles.
- **Pydantic:** (Intended for use) For robust data validation, although not yet heavily used in the current version.

The project follows a clear structure, separating the core logic (`find_empty_folder/core.py`) from the command-line interface (`find_empty_folder/cli.py`).

## Source Code

The source code for this project is available on GitHub: https://github.com/DavidCouronne/find-empty-folder

## Building and Running

The project uses `uv` for dependency management and execution.

### Installation

To install the tool and its dependencies in an editable mode:

```bash
uv pip install -e .
```

To install test dependencies:

```bash
uv pip install -e .[test]
```

### Running the Tool

Once installed, the tool can be run using the entry point defined in `pyproject.toml`. Because it's installed in a virtual environment, you should use `uv run`:

```bash
# Find empty folders in the current directory
uv run find-empty-folder

# Find empty folders in a specific directory
uv run find-empty-folder --input-dir /path/to/dir

# Delete the found empty folders (with confirmation)
uv run find-empty-folder --delete

# Show the version
uv run find-empty-folder --version
```

Alternatively, you can run the module directly:

```bash
uv run python -m find_empty_folder.cli --help
```

### Running Tests

Tests are written using `pytest` and can be run with `uv`:

```bash
uv run pytest
```

## Development Conventions

- **Dependency Management:** All dependencies are managed in `pyproject.toml` and installed using `uv`.
- **Code Style:** The code is formatted using standard Python conventions.
- **CLI:** The main entry point is `find_empty_folder/cli.py`, which uses Typer to define commands and options.
- **Core Logic:** The business logic is located in `find_empty_folder/core.py`.
- **Versioning:** The project version is defined in `pyproject.toml` and is accessible via the `--version` flag.