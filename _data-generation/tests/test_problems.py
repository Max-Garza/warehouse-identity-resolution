"""Each problem is present, at a sensible rate, and recorded in the answer key."""

from datetime import date

import pytest
from data_generation import documentation, names
from data_generation.build import Data, build
from data_generation.tables import SOURCES, TABLES


def _affected(data: Data, problem: str, source: str) -> set[str]:
    return {
        row["record_id"]
        for row in data["problem"]
        if (row["problem"], row["source"]) == (problem, source)
    }


def _people(data: Data) -> dict[str, dict]:
    return {row["person_id"]: row for row in data["person"]}


def _person_of(data: Data, system: str) -> dict[str, dict]:
    people = _people(data)
    return {
        row["record_id"]: people[row["person_id"]]
        for row in data["person_record"]
        if row["system"] == system
    }


def _latest_events(data: Data) -> dict[str, dict]:
    """Return the last details the hospital holds for each medical record."""
    latest: dict[str, dict] = {}
    for row in sorted(data["patient_event"], key=lambda row: (row["event_at"], row["event_id"])):
        if row["event_type"] != "merged":
            latest[row["mrn"]] = row
    return latest


def test_every_problem_appears_even_in_the_small_check_data() -> None:
    """The pipeline check runs at this size, so each case must be there to be handled."""
    data = build(scale=0.1)
    for source in SOURCES:
        for problem in documentation.SOURCES[source].limitations:
            assert _affected(data, problem, source), (source, problem)
    assert {row["kind"] for row in data["lookalike"]} == {"twins", "same_name"}


@pytest.mark.parametrize(
    ("problem", "source", "low", "high"),
    [
        ("duplicate_registration", "ehr", 0.05, 0.09),
        ("duplicate_registration", "clinic", 0.02, 0.05),
        ("nickname", "clinic", 0.06, 0.13),
        ("misspelled_name", "ehr", 0.02, 0.04),
        ("placeholder_birth_date", "ehr", 0.01, 0.02),
        ("old_address", "clinic", 0.05, 0.11),
    ],
)
def test_rates(full: Data, problem: str, source: str, low: float, high: float) -> None:
    """Common enough to matter, rare enough to be believable."""
    records = [row for row in full["person_record"] if row["system"] == source]
    assert low <= len(_affected(full, problem, source)) / len(records) <= high


def test_duplicates_are_the_further_records_of_a_person(full: Data) -> None:
    """Each person has one original per system, and every other record is a duplicate."""
    for source in SOURCES:
        owners = [row["person_id"] for row in full["person_record"] if row["system"] == source]
        further = len(owners) - len(set(owners))
        assert len(_affected(full, "duplicate_registration", source)) == further


def test_answer_key_matches_what_the_hospital_shows(full: Data) -> None:
    """Birth dates and names differ from the truth exactly where the key says so."""
    person_of = _person_of(full, "ehr")
    wrong_date, wrong_name = set(), set()
    for mrn, row in _latest_events(full).items():
        truth = person_of[mrn]
        if row["birth_date"] != truth["birth_date"]:
            wrong_date.add(mrn)
        shown = (row["first_name"], row["last_name"])
        if shown != (truth["first_name"].upper(), truth["last_name"].upper()):
            wrong_name.add(mrn)

    def noted(*problems: str) -> set[str]:
        return set().union(*(_affected(full, problem, "ehr") for problem in problems))

    assert wrong_date == noted("placeholder_birth_date", "swapped_birth_date")
    assert wrong_name == noted("nickname", "misspelled_name", "former_last_name", "temporary_name")


def test_answer_key_matches_what_the_clinic_shows(full: Data) -> None:
    """Nicknames belong to the person's real first name, and sex differs where noted."""
    person_of = _person_of(full, "clinic")
    nicknames = _affected(full, "nickname", "clinic")
    spelled = _affected(full, "misspelled_name", "clinic")
    codes = {"1": "F", "2": "M", "9": None}
    different = set()
    for row in full["patient"]:
        truth = person_of[row["patient_id"]]
        if row["patient_id"] in nicknames - spelled:
            assert row["first_name"] in names.FIRST_NAMES[truth["sex"]][truth["first_name"]]
        if codes[row["sex_code"]] not in (None, truth["sex"]):
            different.add(row["patient_id"])
    assert different == _affected(full, "different_sex", "clinic")


def test_placeholder_birth_date(full: Data) -> None:
    """The same impossible date every time."""
    marked = {row["mrn"] for row in full["patient_event"] if row["birth_date"] == date(1900, 1, 1)}
    assert marked == _affected(full, "placeholder_birth_date", "ehr")


def test_message_problems(full: Data) -> None:
    """Late messages arrive after a later event; redelivered ones repeat an event exactly."""
    rows = {row["message_id"]: row for row in full["patient_event"]}
    by_event: dict[str, list[dict]] = {}
    for row in rows.values():
        by_event.setdefault(row["event_id"], []).append(row)
    again = _affected(full, "redelivered_message", "ehr")
    assert sum(len(copies) - 1 for copies in by_event.values()) == len(again)
    for message in again:
        row = rows[message]
        first = min(by_event[row["event_id"]], key=lambda copy: copy["message_id"])
        own = {"message_id", "received_at"}
        assert first["message_id"] < message
        assert all(first[name] == value for name, value in row.items() if name not in own)
    by_mrn: dict[str, list[dict]] = {}
    for row in rows.values():
        by_mrn.setdefault(row["mrn"], []).append(row)
    for message in _affected(full, "late_message", "ehr"):
        row = rows[message]
        assert any(
            other["event_at"] > row["event_at"] and other["received_at"] < row["received_at"]
            for other in by_mrn[row["mrn"]]
        )


def test_lookalikes_are_hard_to_tell_apart(full: Data) -> None:
    """Twins share everything but a first name; namesakes everything but a birth date."""
    people = _people(full)
    for row in full["lookalike"]:
        one, other = people[row["person_id"]], people[row["other_id"]]
        assert one["household_id"] == other["household_id"]
        assert one["last_name"] == other["last_name"]
        twins = row["kind"] == "twins"
        assert (one["birth_date"] == other["birth_date"]) == twins
        assert (one["first_name"] != other["first_name"]) == twins


def test_lookalikes_reach_the_systems(full: Data) -> None:
    """Both twins, and both namesakes, are often known, so a careless rule would join them."""
    known = {row["person_id"] for row in full["person_record"]}
    for kind in ("twins", "same_name"):
        pairs = [row for row in full["lookalike"] if row["kind"] == kind]
        reached = [row for row in pairs if {row["person_id"], row["other_id"]} <= known]
        assert len(reached) >= 50


def test_households_share_phones(full: Data) -> None:
    """A phone number alone does not identify a person."""
    person_of = _person_of(full, "ehr")
    owners: dict[str, set[str]] = {}
    for mrn, row in _latest_events(full).items():
        if row["phone"]:
            owners.setdefault(row["phone"], set()).add(person_of[mrn]["person_id"])
    assert sum(len(found) > 1 for found in owners.values()) > 1000


def test_sources_do_not_flag_problems(small: Data) -> None:
    """No source column marks a record as wrong."""
    words = ("duplicate", "problem", "late_", "placeholder", "temporary", "nickname", "twin")
    for table in TABLES:
        if table.source in SOURCES:
            for column in table.columns:
                assert not any(word in column.name for word in words), column.name


def test_answer_key_records_resolve(small: Data) -> None:
    """Every record has one identity, and every problem points at something real."""
    known = {
        "mrn": {row["mrn"] for row in small["patient_event"]},
        "message_id": {row["message_id"] for row in small["patient_event"]},
        "patient_id": {row["patient_id"] for row in small["patient"]},
    }
    for system, column in (("ehr", "mrn"), ("clinic", "patient_id")):
        linked = [row["record_id"] for row in small["person_record"] if row["system"] == system]
        assert sorted(linked) == sorted(known[column])
    for row in small["problem"]:
        assert row["record_id"] in known[row["key_column"]], row
