import os
from pathlib import Path
from typing import List
import fnmatch
import shutil

def find_empty_directories(root_dir: Path, ignore_patterns: List[str] = None) -> List[Path]:
    """
    Finds directories that are empty or contain only ignorable files.

    Args:
        root_dir: The directory to scan.
        ignore_patterns: A list of glob patterns for files to ignore.

    Returns:
        A list of paths to empty or nearly-empty directories.
    """
    if ignore_patterns is None:
        ignore_patterns = []

    empty_dirs = []
    for dirpath_str, dirnames, filenames in os.walk(root_dir, topdown=False):
        dirpath = Path(dirpath_str)

        # Check if all subdirectories are already marked as empty
        all_subdirs_are_empty = all((dirpath / d) in empty_dirs for d in dirnames)

        if all_subdirs_are_empty:
            # Check if all files in the current directory are ignorable
            non_ignorable_files = [f for f in filenames if not any(fnmatch.fnmatch(f, p) for p in ignore_patterns)]
            if not non_ignorable_files:
                empty_dirs.append(dirpath)

    return sorted(empty_dirs)

def delete_folders(folders: List[Path]):
    """
    Deletes a list of folders and their contents.

    Args:
        folders: A list of directory paths to delete.
    """
    # Sort by path length in reverse to ensure subdirectories are deleted before parent directories
    folders.sort(key=lambda p: len(str(p)), reverse=True)
    for folder in folders:
        try:
            shutil.rmtree(folder)
        except OSError as e:
            # Re-raise to be handled by the CLI
            raise e