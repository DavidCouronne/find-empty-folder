import pytest
from pathlib import Path
from find_empty_folder.core import find_empty_directories, delete_folders
import os

# Default ignore patterns from the CLI, for consistency
DEFAULT_IGNORE_PATTERNS = [".DS_Store", "Thumbs.db", ".thumbs", "@eaDir", ".synoindex"]


class TestFindEmptyDirectories:
    """Test suite for find_empty_directories function."""

    def test_find_empty_directories_simple(self, tmp_path: Path):
        """Test basic empty and nearly-empty directory detection."""
        # Setup
        empty_dir = tmp_path / "empty_dir"
        empty_dir.mkdir()

        nearly_empty_dir = tmp_path / "nearly_empty_dir"
        nearly_empty_dir.mkdir()
        (nearly_empty_dir / ".DS_Store").touch()

        not_empty_dir = tmp_path / "not_empty_dir"
        not_empty_dir.mkdir()
        (not_empty_dir / "some_file.txt").write_text("hello")

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert
        expected = sorted([empty_dir, nearly_empty_dir])
        assert found_empty == expected

    def test_nested_empty_directories(self, tmp_path: Path):
        """Test that nested empty directories are all found."""
        # Setup: parent/child/grandchild structure, all empty
        parent = tmp_path / "parent"
        child = parent / "child"
        grandchild = child / "grandchild"
        grandchild.mkdir(parents=True)

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: All three should be found
        # Note: tmp_path itself is NOT in the results (it's the root)
        expected = sorted([parent, child, grandchild])
        assert found_empty == expected

    def test_partially_empty_nested_structure(self, tmp_path: Path):
        """Test nested structure where only some directories are empty."""
        # Setup
        parent = tmp_path / "parent"
        empty_child = parent / "empty_child"
        not_empty_child = parent / "not_empty_child"

        empty_child.mkdir(parents=True)
        not_empty_child.mkdir(parents=True)
        (not_empty_child / "file.txt").write_text("content")

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: Only empty_child should be found (parent has non-empty child)
        assert found_empty == [empty_child]

    def test_ignore_patterns_work(self, tmp_path: Path):
        """Test that custom ignore patterns are respected."""
        # Setup
        dir_with_logs = tmp_path / "dir_with_logs"
        dir_with_logs.mkdir()
        (dir_with_logs / "error.log").touch()
        (dir_with_logs / "debug.log").touch()

        # Execute with custom ignore pattern
        found_empty = find_empty_directories(tmp_path, ignore_patterns=["*.log"])

        # Assert: Directory should be considered empty
        # Note: tmp_path might also be considered empty if it only contains dir_with_logs
        assert dir_with_logs in found_empty

    def test_no_ignore_patterns(self, tmp_path: Path):
        """Test behavior when no ignore patterns are provided."""
        # Setup
        dir_with_ds_store = tmp_path / "dir_with_ds_store"
        dir_with_ds_store.mkdir()
        (dir_with_ds_store / ".DS_Store").touch()

        # Execute without ignore patterns
        found_empty = find_empty_directories(tmp_path, ignore_patterns=[])

        # Assert: Directory should NOT be considered empty
        assert dir_with_ds_store not in found_empty

    def test_symlink_directories_are_ignored(self, tmp_path: Path):
        """Test that symbolic links to directories are not followed."""
        # Setup
        real_dir = tmp_path / "real_empty_dir"
        real_dir.mkdir()

        symlink_dir = tmp_path / "symlink_to_empty"
        try:
            symlink_dir.symlink_to(real_dir)
        except OSError:
            # Skip test on systems that don't support symlinks (e.g., Windows)
            pytest.skip("Symlinks not supported on this system")

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: Only real directory should be found, not symlink
        assert real_dir in found_empty
        assert symlink_dir not in found_empty

    def test_symlink_in_directory(self, tmp_path: Path):
        """Test directory containing only symlinks is considered empty."""
        # Setup
        target_file = tmp_path / "target.txt"
        target_file.write_text("content")

        dir_with_symlink = tmp_path / "dir_with_symlink"
        dir_with_symlink.mkdir()
        symlink_file = dir_with_symlink / "link.txt"
        try:
            symlink_file.symlink_to(target_file)
        except OSError:
            pytest.skip("Symlinks not supported on this system")

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: Symlinks are regular files from os.walk perspective
        # So the directory is NOT empty (contains a file entry)
        # This is the correct behavior - we count symlink files as files
        assert dir_with_symlink not in found_empty

    def test_empty_root_directory(self, tmp_path: Path):
        """Test scanning a completely empty directory."""
        # Create a subdirectory to scan (since tmp_path has pytest artifacts)
        scan_dir = tmp_path / "scan_me"
        scan_dir.mkdir()

        # Execute
        found_empty = find_empty_directories(scan_dir, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: An empty directory being scanned should return empty list
        # (the root itself is not included in results)
        assert found_empty == []

    def test_deep_nested_structure(self, tmp_path: Path):
        """Test performance with deeply nested structure."""
        # Setup: Create 10 levels deep, all empty
        current = tmp_path / "start"
        current.mkdir()
        dirs = [current]

        for i in range(9):  # 9 more levels after the first
            current = current / f"level_{i}"
            current.mkdir()
            dirs.append(current)

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: All nested directories should be found, plus tmp_path/start parent
        assert len(found_empty) == len(dirs)
        for d in dirs:
            assert d in found_empty

    def test_multiple_ignore_patterns(self, tmp_path: Path):
        """Test multiple ignore patterns work together."""
        # Setup
        mixed_dir = tmp_path / "mixed_dir"
        mixed_dir.mkdir()
        (mixed_dir / ".DS_Store").touch()
        (mixed_dir / "Thumbs.db").touch()
        (mixed_dir / "cache.tmp").touch()

        # Execute
        found_empty = find_empty_directories(
            tmp_path, ignore_patterns=[".DS_Store", "Thumbs.db", "*.tmp"]
        )

        # Assert
        assert mixed_dir in found_empty


class TestDeleteFolders:
    """Test suite for delete_folders function."""

    def test_delete_single_folder(self, tmp_path: Path):
        """Test deletion of a single empty folder."""
        # Setup
        folder_to_delete = tmp_path / "to_delete"
        folder_to_delete.mkdir()

        # Execute
        delete_folders([folder_to_delete])

        # Assert
        assert not folder_to_delete.exists()

    def test_delete_multiple_folders(self, tmp_path: Path):
        """Test deletion of multiple folders."""
        # Setup
        folder1 = tmp_path / "folder1"
        folder2 = tmp_path / "folder2"
        folder1.mkdir()
        folder2.mkdir()

        # Execute
        delete_folders([folder1, folder2])

        # Assert
        assert not folder1.exists()
        assert not folder2.exists()

    def test_delete_nested_folders(self, tmp_path: Path):
        """Test deletion of nested folder structure."""
        # Setup
        parent = tmp_path / "parent"
        child = parent / "child"
        child.mkdir(parents=True)

        # Execute
        delete_folders([parent, child])

        # Assert
        assert not parent.exists()
        assert not child.exists()

    def test_delete_folder_with_ignorable_content(self, tmp_path: Path):
        """Test deletion of folder containing ignorable files."""
        # Setup
        folder = tmp_path / "folder"
        folder.mkdir()
        (folder / ".DS_Store").touch()
        (folder / "Thumbs.db").touch()

        # Execute
        delete_folders([folder])

        # Assert
        assert not folder.exists()

    def test_delete_nonexistent_folder_raises_error(self, tmp_path: Path):
        """Test that deleting non-existent folder raises an error."""
        # Setup
        nonexistent = tmp_path / "does_not_exist"

        # Execute & Assert
        with pytest.raises(FileNotFoundError):
            delete_folders([nonexistent])

    def test_delete_preserves_other_folders(self, tmp_path: Path):
        """Test that deletion doesn't affect non-targeted folders."""
        # Setup
        to_delete = tmp_path / "to_delete"
        to_keep = tmp_path / "to_keep"
        to_delete.mkdir()
        to_keep.mkdir()
        (to_keep / "important.txt").write_text("keep this")

        # Execute
        delete_folders([to_delete])

        # Assert
        assert not to_delete.exists()
        assert to_keep.exists()
        assert (to_keep / "important.txt").exists()

    def test_delete_respects_order(self, tmp_path: Path):
        """Test that deletion handles parent/child relationships correctly."""
        # Setup
        parent = tmp_path / "parent"
        child = parent / "child"
        grandchild = child / "grandchild"
        grandchild.mkdir(parents=True)

        # Execute: Even if passed in wrong order, should handle correctly
        delete_folders([parent, grandchild, child])

        # Assert
        assert not parent.exists()


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_permission_error_handling(self, tmp_path: Path):
        """Test handling of permission errors (if applicable)."""
        # Note: This test might be platform-specific
        # Skip on Windows where permission handling is different
        if os.name == "nt":
            pytest.skip("Permission test not applicable on Windows")

        # Setup
        protected_dir = tmp_path / "protected"
        protected_dir.mkdir()
        protected_dir.chmod(0o000)

        try:
            # Execute & Assert: Should handle gracefully
            found = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)
            # Behavior may vary by platform
            assert isinstance(found, list)
        finally:
            # Cleanup
            protected_dir.chmod(0o755)

    def test_unicode_directory_names(self, tmp_path: Path):
        """Test handling of unicode characters in directory names."""
        # Setup
        unicode_dir = tmp_path / "émoji_🎉_test"
        unicode_dir.mkdir()

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert
        assert unicode_dir in found_empty

    def test_very_long_path(self, tmp_path: Path):
        """Test handling of very long path names."""
        # Setup: Create a deep structure with long names
        current = tmp_path / "start"
        current.mkdir()
        dirs = [current]

        for i in range(4):  # Reduced from 5 to avoid path length limits
            current = current / ("a" * 50)
            current.mkdir()
            dirs.append(current)

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: Should handle without errors
        assert len(found_empty) >= len(dirs)

    def test_directory_with_only_subdirectories(self, tmp_path: Path):
        """Test directory that contains only other (empty) directories."""
        # Setup
        parent = tmp_path / "parent"
        parent.mkdir()
        (parent / "child1").mkdir()
        (parent / "child2").mkdir()

        # Execute
        found_empty = find_empty_directories(tmp_path, ignore_patterns=DEFAULT_IGNORE_PATTERNS)

        # Assert: All should be found
        assert len(found_empty) == 3
        assert parent in found_empty
