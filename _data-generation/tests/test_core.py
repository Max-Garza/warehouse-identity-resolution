"""Seeded draws, recording errors and table definitions."""

from datetime import date

import pytest
from data_generation import tables
from data_generation.people import value_on
from data_generation.randomness import Stream
from data_generation.registrations import misspell


def test_streams_are_independent() -> None:
    """Drawing from one subject does not change what another gets."""
    alone = [Stream(1, "pay").fraction() for _ in range(3)]
    other = Stream(1, "exits")
    other.fraction()
    assert [Stream(1, "pay").fraction() for _ in range(3)] == alone
    assert Stream(1, "pay").fraction() != Stream(1, "exits").fraction()
    assert Stream(1, "pay").fraction() != Stream(2, "pay").fraction()


def test_draws_stay_in_range() -> None:
    """Both ends of a range can be drawn, and nothing outside it."""
    stream = Stream(1, "x")
    assert {stream.between(2, 4) for _ in range(200)} == {2, 3, 4}
    assert {stream.weighted([("a", 1), ("b", 0)]) for _ in range(50)} == {"a"}


def test_drawing_from_nothing_fails() -> None:
    """Empty input is an error, except for a sample, which is empty."""
    stream = Stream(1, "x")
    with pytest.raises(ValueError):
        stream.choice([])
    with pytest.raises(ValueError):
        stream.weighted([])
    assert stream.sample([], 3) == []
    assert stream.sample([1, 2, 3], -1) == []
    assert stream.sample([1, 2, 3], 9) == [1, 2, 3]


def test_value_on_a_day() -> None:
    """A change applies from its own day."""
    history = ((date.min, "old"), (date(2024, 5, 1), "new"))
    assert value_on(history, date(2024, 4, 30)) == "old"
    assert value_on(history, date(2024, 5, 1)) == "new"


@pytest.mark.parametrize("name", ["Li", "Ana", "Anna", "Elizabeth", "Aaaa"])
def test_misspelling_changes_the_name_but_not_its_first_letter(name: str) -> None:
    """Every position gives a different, similar name."""
    for position in range(10):
        wrong = misspell(name, position)
        assert wrong != name
        assert wrong[0] == name[0]
        assert abs(len(wrong) - len(name)) <= 1


def test_every_column_is_described() -> None:
    """The documents are built from these, so none may be blank or unknown."""
    for table in tables.TABLES:
        names = [column.name for column in table.columns]
        assert len(names) == len(set(names)), table.name
        assert set(table.key) <= set(names), table.name
        for column in table.columns:
            assert column.kind in {"text", "integer", "boolean", "date", "timestamp"}
            assert column.description
