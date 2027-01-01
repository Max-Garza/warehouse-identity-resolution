"""The source documents match the definitions."""

from pathlib import Path

import pytest
from data_generation import documentation
from data_generation.build import Data
from data_generation.tables import SOURCES, TABLES

ROOT = Path(__file__).resolve().parents[2]


def test_committed_documents_are_up_to_date() -> None:
    """Checked once the patient sources exist and their documents are committed."""
    if not (ROOT / documentation.FOLDER).is_dir():
        pytest.skip("the source documents have not been generated yet")
    assert documentation.stale(ROOT) == [], f"run '{documentation.REGENERATE}'"


def test_a_changed_or_missing_document_is_stale(tmp_path: Path) -> None:
    """Writing brings every document up to date, and an edit is noticed."""
    written = documentation.write_documents(tmp_path)
    assert len(written) == len(SOURCES)
    assert documentation.stale(tmp_path) == []
    written[0].write_text("edited", encoding="utf-8")
    assert documentation.stale(tmp_path) == [written[0]]


@pytest.mark.parametrize("source", SOURCES)
def test_every_table_and_column_is_listed(source: str) -> None:
    """The document covers each table of its source and each of their columns."""
    text = documentation.render(source)
    for table in (table for table in TABLES if table.source == source):
        assert f"### {table.name}" in text
        assert all(f"| `{column.name}` |" in text for column in table.columns)
    assert "Business owners" not in text and "@" not in text


def test_every_problem_is_described_where_it_occurs(small: Data) -> None:
    """Each problem in the answer key appears in its source's limitations."""
    for row in small["problem"]:
        assert row["problem"] in documentation.SOURCES[row["source"]].limitations, row
