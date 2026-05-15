"""Pytest configuration and shared fixtures."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

# Ensure tests can import the package
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Fake API key for tests
os.environ.setdefault("PAYMO_API_KEY", "test_api_key_abc123")
os.environ.setdefault("PAYMOMO_BASE_URL", "https://app.paymoapp.com/api/")


@pytest.fixture
def temp_file():
    """Create a real temporary file for upload tests."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("hello paymo\n")
        path = f.name
    yield path
    Path(path).unlink(missing_ok=True)


@pytest.fixture
def missing_file():
    """Return a path that does not exist."""
    return "/nonexistent/path/to/file.txt"