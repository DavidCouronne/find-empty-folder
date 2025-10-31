import pytest
from pathlib import Path
from find_empty_folder.core import find_empty_directories

# Default ignore patterns from the CLI, for consistency
DEFAULT_IGNORE_PATTERNS = [".DS_Store", "Thumbs.db", ".thumbs", "@eaDir", ".synoindex"]

def test_find_empty_directories_simple(tmp_path: Path):
    # 1. Setup the test directory structure
    base_dir = tmp_path

    empty_dir = base_dir / "empty_dir"
    empty_dir.mkdir()

    nearly_empty_dir = base_dir / "nearly_empty_dir"
    nearly_empty_dir.mkdir()
    (nearly_empty_dir / ".DS_Store").touch()

    not_empty_dir = base_dir / "not_empty_dir"
    not_empty_dir.mkdir()
    (not_empty_dir / "some_file.txt").write_text("hello")

    # 2. Run the function
    found_empty = find_empty_directories(base_dir, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

    # 3. Assert the results
    # The function returns a sorted list of paths
    expected = sorted([empty_dir, nearly_empty_dir])
    assert found_empty == expected
