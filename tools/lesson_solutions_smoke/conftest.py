"""Pytest configuration for lesson solution smoke tests."""

from __future__ import annotations

import sys
from pathlib import Path

# Allow `from smoke_lib import ...` when pytest loads tests from this directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))