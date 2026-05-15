"""Authentication helpers for Paymo API."""
from __future__ import annotations

import os


def get_api_key() -> str:
    """Return PAYMO_API_KEY from environment, raising if missing."""
    key = os.environ.get("PAYMO_API_KEY")
    if not key:
        raise ValueError("PAYMO_API_KEY environment variable is not set")
    return key