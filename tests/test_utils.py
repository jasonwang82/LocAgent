"""Tests for utility modules."""
import os
import json
import pytest
from util.utils import (
    convert_to_json,
    load_jsonl,
    write_to_jsonl,
    append_to_jsonl,
    load_json,
    clear_file,
    backup_file,
    delete_file,
)
from plugins.location_tools.utils.util import (
    find_matching_files_from_list,
    merge_intervals,
    extract_file_to_code,
)


class TestJsonUtils:
    """Tests for JSON utility functions."""

    @pytest.mark.unit
    def test_load_jsonl(self, temp_dir):
        """Test loading JSONL file."""
        file_path = os.path.join(temp_dir, "test.jsonl")
        data = [{"id": 1, "name": "test1"}, {"id": 2, "name": "test2"}]

        with open(file_path, 'w') as f:
            for item in data:
                f.write(json.dumps(item) + "\n")

        result = load_jsonl(file_path)
        assert len(result) == 2
        assert result[0]["id"] == 1
        assert result[1]["name"] == "test2"

    @pytest.mark.unit
    def test_write_to_jsonl(self, temp_dir):
        """Test writing to JSONL file."""
        file_path = os.path.join(temp_dir, "output.jsonl")
        data = [{"key": "value1"}, {"key": "value2"}]

        write_to_jsonl(data, file_path)

        # Verify file was created and contents are correct
        assert os.path.exists(file_path)
        result = load_jsonl(file_path)
        assert len(result) == 2
        assert result[0]["key"] == "value1"

    @pytest.mark.unit
    def test_append_to_jsonl(self, temp_dir):
        """Test appending to JSONL file."""
        file_path = os.path.join(temp_dir, "append.jsonl")

        # Write initial data
        append_to_jsonl({"id": 1}, file_path)
        append_to_jsonl({"id": 2}, file_path)

        # Verify both entries exist
        result = load_jsonl(file_path)
        assert len(result) == 2
        assert result[0]["id"] == 1
        assert result[1]["id"] == 2

    @pytest.mark.unit
    def test_load_json(self, temp_dir):
        """Test loading regular JSON file."""
        file_path = os.path.join(temp_dir, "test.json")
        data = {"key": "value", "number": 42}

        with open(file_path, 'w') as f:
            json.dump(data, f)

        result = load_json(file_path)
        assert result["key"] == "value"
        assert result["number"] == 42

    @pytest.mark.unit
    def test_clear_file(self, temp_dir):
        """Test clearing file contents."""
        file_path = os.path.join(temp_dir, "clear.txt")

        # Write some content
        with open(file_path, 'w') as f:
            f.write("some content")

        # Clear the file
        clear_file(file_path)

        # Verify file is empty
        with open(file_path, 'r') as f:
            content = f.read()
        assert content == ""

    @pytest.mark.unit
    def test_backup_file(self, temp_dir):
        """Test creating backup of a file."""
        file_path = os.path.join(temp_dir, "original.txt")

        # Create original file
        with open(file_path, 'w') as f:
            f.write("original content")

        # Create backup
        backup_path = backup_file(file_path)

        # Verify backup exists
        assert os.path.exists(backup_path)
        assert backup_path == file_path + ".backup"

        # Verify backup has same content
        with open(backup_path, 'r') as f:
            content = f.read()
        assert content == "original content"

    @pytest.mark.unit
    def test_delete_file(self, temp_dir):
        """Test deleting a file."""
        file_path = os.path.join(temp_dir, "delete.txt")

        # Create file
        with open(file_path, 'w') as f:
            f.write("to be deleted")

        assert os.path.exists(file_path)

        # Delete file
        delete_file(file_path)

        # Verify file is deleted
        assert not os.path.exists(file_path)

    @pytest.mark.unit
    def test_delete_nonexistent_file(self, temp_dir, capsys):
        """Test deleting a file that doesn't exist."""
        file_path = os.path.join(temp_dir, "nonexistent.txt")

        # Should not raise error
        delete_file(file_path)

        # Check that error message was printed
        captured = capsys.readouterr()
        assert "does not exist" in captured.out


class TestFileMatching:
    """Tests for file matching utilities."""

    @pytest.mark.unit
    def test_find_matching_files_keyword(self):
        """Test finding files by keyword."""
        file_list = [
            "src/main.py",
            "src/utils/helper.py",
            "tests/test_main.py",
            "docs/README.md",
        ]

        # Search by keyword
        result = find_matching_files_from_list(file_list, "main")
        assert len(result) == 2
        assert "src/main.py" in result
        assert "tests/test_main.py" in result

    @pytest.mark.unit
    def test_find_matching_files_glob(self):
        """Test finding files by glob pattern."""
        file_list = [
            "src/main.py",
            "src/utils/helper.py",
            "tests/test_main.py",
            "docs/README.md",
        ]

        # Search by glob pattern
        result = find_matching_files_from_list(file_list, "*.py")
        assert len(result) == 3
        assert all(f.endswith(".py") for f in result)

    @pytest.mark.unit
    def test_find_matching_files_complex_pattern(self):
        """Test finding files with complex pattern."""
        file_list = [
            "src/main.py",
            "src/utils/helper.py",
            "tests/test_main.py",
            "tests/test_utils.py",
        ]

        # Search with wildcard
        result = find_matching_files_from_list(file_list, "*/test_*.py")
        assert len(result) == 2

    @pytest.mark.unit
    def test_find_matching_files_no_match(self):
        """Test finding files with no matches."""
        file_list = [
            "src/main.py",
            "src/utils/helper.py",
        ]

        result = find_matching_files_from_list(file_list, "nonexistent")
        assert len(result) == 0


class TestMergeIntervals:
    """Tests for merge_intervals function."""

    @pytest.mark.unit
    def test_merge_overlapping_intervals(self):
        """Test merging overlapping intervals."""
        intervals = [(1, 3), (2, 5), (7, 9)]
        result = merge_intervals(intervals)

        assert len(result) == 2
        assert (1, 5) in result
        assert (7, 9) in result

    @pytest.mark.unit
    def test_merge_adjacent_intervals(self):
        """Test merging adjacent intervals."""
        intervals = [(1, 3), (3, 5), (5, 7)]
        result = merge_intervals(intervals)

        # Adjacent intervals should be merged
        assert len(result) == 1
        assert result[0] == (1, 7)

    @pytest.mark.unit
    def test_merge_non_overlapping_intervals(self):
        """Test non-overlapping intervals remain separate."""
        intervals = [(1, 2), (4, 5), (7, 8)]
        result = merge_intervals(intervals)

        assert len(result) == 3
        assert (1, 2) in result
        assert (4, 5) in result
        assert (7, 8) in result

    @pytest.mark.unit
    def test_merge_empty_intervals(self):
        """Test empty interval list."""
        result = merge_intervals([])
        assert result == []

    @pytest.mark.unit
    def test_merge_single_interval(self):
        """Test single interval."""
        intervals = [(1, 5)]
        result = merge_intervals(intervals)

        assert len(result) == 1
        assert result[0] == (1, 5)

    @pytest.mark.unit
    def test_merge_unsorted_intervals(self):
        """Test merging unsorted intervals."""
        intervals = [(7, 9), (1, 3), (4, 6)]
        result = merge_intervals(intervals)

        # Should sort and then merge
        assert len(result) == 3


class TestExtractFileToCode:
    """Tests for extract_file_to_code function."""

    @pytest.mark.unit
    def test_extract_single_file(self):
        """Test extracting a single file and code block."""
        raw_content = """src/main.py
```
def main():
    pass
```"""

        result = extract_file_to_code(raw_content)

        assert len(result) == 1
        assert "src/main.py" in result
        assert "def main():" in result["src/main.py"]

    @pytest.mark.unit
    def test_extract_multiple_files(self):
        """Test extracting multiple files and code blocks."""
        raw_content = """src/main.py
```
def main():
    pass
```
src/utils.py
```
def helper():
    pass
```"""

        result = extract_file_to_code(raw_content)

        assert len(result) == 2
        assert "src/main.py" in result
        assert "src/utils.py" in result
        assert "def main():" in result["src/main.py"]
        assert "def helper():" in result["src/utils.py"]

    @pytest.mark.unit
    def test_extract_no_matches(self):
        """Test extraction with no valid patterns."""
        raw_content = "No code blocks here"

        result = extract_file_to_code(raw_content)

        assert len(result) == 0

    @pytest.mark.unit
    def test_extract_multiline_code(self):
        """Test extracting multiline code blocks."""
        raw_content = """test.py
```
def func():
    x = 1
    y = 2
    return x + y
```"""

        result = extract_file_to_code(raw_content)

        assert len(result) == 1
        assert "test.py" in result
        code = result["test.py"]
        assert "def func():" in code
        assert "return x + y" in code
