"""Fixtures for tests that need a built pipeline.

``scripts/pipeline.py verify`` runs them with ``ANALYTICS_BUILD`` naming the data folder of a
finished run. Without it they are skipped.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import duckdb
import pytest


@pytest.fixture(scope="session")
def build_dir() -> Path:
    """The data folder of a finished pipeline run."""
    value = os.environ.get("ANALYTICS_BUILD")
    if not value:
        pytest.skip("needs a built pipeline: set ANALYTICS_BUILD to its data folder")
    return Path(value).resolve()


@pytest.fixture
def warehouse(build_dir: Path) -> Iterator[duckdb.DuckDBPyConnection]:
    """A read-only connection to the built warehouse."""
    with duckdb.connect(str(build_dir / "warehouse.duckdb"), read_only=True) as connection:
        yield connection
