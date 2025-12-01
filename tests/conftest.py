"""Pytest configuration and shared fixtures."""
import os
import tempfile
import shutil
import pytest
from pathlib import Path


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    temp_path = tempfile.mkdtemp()
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_python_file(temp_dir):
    """Create a sample Python file for testing."""
    content = '''
def add(a, b):
    """Add two numbers."""
    return a + b

class Calculator:
    """Simple calculator class."""

    def multiply(self, a, b):
        """Multiply two numbers."""
        return a * b

    def divide(self, a, b):
        """Divide two numbers."""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
'''
    file_path = os.path.join(temp_dir, "sample.py")
    with open(file_path, 'w') as f:
        f.write(content)
    return file_path


@pytest.fixture
def sample_repo(temp_dir):
    """Create a sample repository structure for testing."""
    # Create directory structure
    os.makedirs(os.path.join(temp_dir, "src"))
    os.makedirs(os.path.join(temp_dir, "src", "utils"))
    os.makedirs(os.path.join(temp_dir, "tests"))

    # Create __init__.py files
    Path(os.path.join(temp_dir, "src", "__init__.py")).touch()
    Path(os.path.join(temp_dir, "src", "utils", "__init__.py")).touch()

    # Create main.py
    main_content = '''
from src.utils.helpers import helper_func

def main():
    """Main function."""
    result = helper_func()
    return result

class MainClass:
    """Main class."""

    def run(self):
        """Run method."""
        return "running"
'''
    with open(os.path.join(temp_dir, "src", "main.py"), 'w') as f:
        f.write(main_content)

    # Create helpers.py
    helpers_content = '''
def helper_func():
    """Helper function."""
    return "helper"

class HelperClass:
    """Helper class."""

    def assist(self):
        """Assist method."""
        return "assisting"
'''
    with open(os.path.join(temp_dir, "src", "utils", "helpers.py"), 'w') as f:
        f.write(helpers_content)

    return temp_dir
