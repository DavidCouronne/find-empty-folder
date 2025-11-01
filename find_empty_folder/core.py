import os
from pathlib import Path
from typing import List, Set
import fnmatch
import shutil
from pydantic import BaseModel, Field, field_validator


class ScanConfig(BaseModel):
    """Configuration for directory scanning with validation."""

    root_dir: Path = Field(..., description="Root directory to scan")
    ignore_patterns: List[str] = Field(
        default_factory=list, description="List of glob patterns for files to ignore"
    )
    follow_symlinks: bool = Field(default=False, description="Whether to follow symbolic links")

    @field_validator("root_dir")
    @classmethod
    def validate_root_dir(cls, v: Path) -> Path:
        """Ensure root directory exists and is a directory."""
        if not v.exists():
            raise ValueError(f"Directory does not exist: {v}")
        if not v.is_dir():
            raise ValueError(f"Path is not a directory: {v}")
        return v.resolve()

    @field_validator("ignore_patterns")
    @classmethod
    def validate_patterns(cls, v: List[str]) -> List[str]:
        """Ensure patterns are valid."""
        if v is None:
            return []
        return [p.strip() for p in v if p.strip()]


class ScanResult(BaseModel):
    """Result of directory scan."""

    empty_directories: List[Path] = Field(default_factory=list)
    total_scanned: int = Field(default=0, description="Total directories scanned")
    symlinks_skipped: int = Field(default=0, description="Number of symlinks skipped")
    errors: List[str] = Field(default_factory=list, description="Errors encountered")

    def __len__(self) -> int:
        """Return number of empty directories found."""
        return len(self.empty_directories)


def find_empty_directories(
    root_dir: Path, ignore_patterns: List[str] = None, follow_symlinks: bool = False
) -> List[Path]:
    """
    Finds directories that are empty or contain only ignorable files.

    This function performs a bottom-up traversal of the directory tree,
    using a set for O(1) lookup performance when checking if subdirectories
    are empty.

    Args:
        root_dir: The directory to scan.
        ignore_patterns: A list of glob patterns for files to ignore.
        follow_symlinks: Whether to follow symbolic links (default: False).

    Returns:
        A sorted list of paths to empty or nearly-empty directories.

    Raises:
        ValueError: If root_dir doesn't exist or is not a directory.

    Example:
        >>> empty_dirs = find_empty_directories(
        ...     Path("/home/user/documents"),
        ...     ignore_patterns=[".DS_Store", "*.tmp"]
        ... )
    """
    # Validate and prepare configuration
    try:
        config = ScanConfig(
            root_dir=root_dir,
            ignore_patterns=ignore_patterns or [],
            follow_symlinks=follow_symlinks,
        )
    except ValueError as e:
        raise ValueError(f"Invalid configuration: {e}")

    # Use set for O(1) lookup instead of list's O(n)
    empty_dirs: Set[Path] = set()

    # Walk the directory tree bottom-up (topdown=False)
    for dirpath_str, dirnames, filenames in os.walk(
        config.root_dir, topdown=False, followlinks=config.follow_symlinks
    ):
        dirpath = Path(dirpath_str)

        # Skip the root directory itself from being added to results
        if dirpath == config.root_dir:
            continue

        # Skip symbolic links unless explicitly following them
        if not config.follow_symlinks and dirpath.is_symlink():
            continue

        # Check if all subdirectories are already marked as empty
        # Using set membership is O(1) vs list's O(n)
        all_subdirs_are_empty = all((dirpath / dirname) in empty_dirs for dirname in dirnames)

        if all_subdirs_are_empty:
            # Filter out files matching ignore patterns
            non_ignorable_files = [
                f for f in filenames if not _should_ignore_file(f, config.ignore_patterns)
            ]

            # If no non-ignorable files, directory is considered empty
            if not non_ignorable_files:
                empty_dirs.add(dirpath)

    # Return sorted list for consistent output
    return sorted(empty_dirs)


def find_empty_directories_detailed(
    root_dir: Path, ignore_patterns: List[str] = None, follow_symlinks: bool = False
) -> ScanResult:
    """
    Finds empty directories with detailed statistics.

    This is an enhanced version that returns a ScanResult object with
    additional metadata about the scan operation.

    Args:
        root_dir: The directory to scan.
        ignore_patterns: A list of glob patterns for files to ignore.
        follow_symlinks: Whether to follow symbolic links.

    Returns:
        ScanResult object containing empty directories and statistics.
    """
    try:
        config = ScanConfig(
            root_dir=root_dir,
            ignore_patterns=ignore_patterns or [],
            follow_symlinks=follow_symlinks,
        )
    except ValueError as e:
        return ScanResult(errors=[str(e)])

    empty_dirs: Set[Path] = set()
    total_scanned = 0
    symlinks_skipped = 0
    errors = []

    try:
        for dirpath_str, dirnames, filenames in os.walk(
            config.root_dir, topdown=False, followlinks=config.follow_symlinks
        ):
            dirpath = Path(dirpath_str)
            total_scanned += 1

            # Track symlinks
            if not config.follow_symlinks and dirpath.is_symlink():
                symlinks_skipped += 1
                continue

            all_subdirs_are_empty = all((dirpath / dirname) in empty_dirs for dirname in dirnames)

            if all_subdirs_are_empty:
                non_ignorable_files = [
                    f for f in filenames if not _should_ignore_file(f, config.ignore_patterns)
                ]

                if not non_ignorable_files:
                    empty_dirs.add(dirpath)

    except PermissionError as e:
        errors.append(f"Permission denied: {e}")
    except Exception as e:
        errors.append(f"Error during scan: {e}")

    return ScanResult(
        empty_directories=sorted(empty_dirs),
        total_scanned=total_scanned,
        symlinks_skipped=symlinks_skipped,
        errors=errors,
    )


def _should_ignore_file(filename: str, patterns: List[str]) -> bool:
    """
    Check if a file should be ignored based on patterns.

    Args:
        filename: Name of the file to check.
        patterns: List of glob patterns.

    Returns:
        True if file matches any ignore pattern.
    """
    return any(fnmatch.fnmatch(filename, pattern) for pattern in patterns)


def delete_folders(folders: List[Path], dry_run: bool = False) -> List[Path]:
    """
    Deletes a list of folders and their contents.

    Args:
        folders: A list of directory paths to delete.
        dry_run: If True, don't actually delete, just return what would be deleted.

    Returns:
        List of folders that were (or would be) deleted.

    Raises:
        OSError: If deletion fails for any folder.
        FileNotFoundError: If a folder doesn't exist.

    Example:
        >>> folders_to_delete = [Path("/tmp/empty1"), Path("/tmp/empty2")]
        >>> deleted = delete_folders(folders_to_delete)
        >>> print(f"Deleted {len(deleted)} folders")
    """
    if not folders:
        return []

    # Sort by path depth (deepest first) to avoid deleting parents before children
    sorted_folders = sorted(folders, key=lambda p: len(p.parts), reverse=True)
    deleted = []

    for folder in sorted_folders:
        if not folder.exists():
            raise FileNotFoundError(f"Folder does not exist: {folder}")

        if not folder.is_dir():
            raise ValueError(f"Path is not a directory: {folder}")

        # Skip symlinks to avoid unexpected behavior
        if folder.is_symlink():
            continue

        if not dry_run:
            try:
                shutil.rmtree(folder)
                deleted.append(folder)
            except OSError as e:
                # Re-raise with more context
                raise OSError(f"Failed to delete {folder}: {e}") from e
        else:
            # In dry-run mode, just record what would be deleted
            deleted.append(folder)

    return deleted


def calculate_total_size(folders: List[Path]) -> int:
    """
    Calculate total size of folders in bytes.

    Args:
        folders: List of folder paths.

    Returns:
        Total size in bytes.
    """
    total_size = 0
    for folder in folders:
        try:
            for dirpath, dirnames, filenames in os.walk(folder):
                for filename in filenames:
                    filepath = Path(dirpath) / filename
                    if filepath.exists() and not filepath.is_symlink():
                        total_size += filepath.stat().st_size
        except (OSError, PermissionError):
            # Skip folders we can't access
            continue
    return total_size


def format_size(size_bytes: int) -> str:
    """
    Format size in bytes to human-readable string.

    Args:
        size_bytes: Size in bytes.

    Returns:
        Formatted string (e.g., "1.5 MB").
    """
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"
