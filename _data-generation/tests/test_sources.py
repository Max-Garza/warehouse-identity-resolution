"""The source tables are consistent, source-shaped, fictional and the right size."""

from datetime import date, datetime

from data_generation import settings
from data_generation.build import Data
from data_generation.tables import SOURCES, TABLES


def _events(data: Data) -> dict[str, list[dict]]:
    """Return each medical record's distinct events in the order they happened."""
    events = {row["event_id"]: row for row in data["patient_event"]}
    records: dict[str, list[dict]] = {}
    for row in sorted(events.values(), key=lambda row: (row["event_at"], row["event_id"])):
        records.setdefault(row["mrn"], []).append(row)
    return records


def test_keys_are_unique_and_present(small: Data) -> None:
    """Every table's key identifies one row."""
    for table in TABLES:
        keys = [tuple(row[name] for name in table.key) for row in small[table.name]]
        assert keys, table.name
        assert len(keys) == len(set(keys)), table.name


def test_references_resolve(small: Data) -> None:
    """Rows point at rows that exist."""
    links = (
        ("patient", "sex_code", "sex"),
        ("patient_address", "patient_id", "patient"),
        ("patient_address", "postal_code", "postal_code"),
        ("patient_phone", "patient_id", "patient"),
        ("patient_email", "patient_id", "patient"),
        ("patient_race", "patient_id", "patient"),
        ("patient_race", "race_code", "race"),
        ("person_record", "person_id", "person"),
        ("lookalike", "person_id", "person"),
    )
    for table, column, target in links:
        known = {row[column] for row in small[target]}
        assert {row[column] for row in small[table]} <= known, (table, column)


def test_each_record_registers_once_then_updates_and_may_end_merged(full: Data) -> None:
    """Nothing follows a merge, and only a merge names a surviving record."""
    records = _events(full)
    for events in records.values():
        kinds = [event["event_type"] for event in events]
        assert kinds[0] == "registered"
        assert set(kinds[1:-1]) <= {"updated"}
        assert kinds[-1] in {"registered", "updated", "merged"}
        for event in events:
            merged = event["event_type"] == "merged"
            assert (event["surviving_mrn"] is not None) == merged
            assert (event["last_name"] is None) == merged
            assert event["surviving_mrn"] is None or event["surviving_mrn"] in records


def test_merges_join_records_of_one_person_and_can_chain(full: Data) -> None:
    """The hospital is always right about a merge, and never merges in a circle."""
    person = {
        row["record_id"]: row["person_id"]
        for row in full["person_record"]
        if row["system"] == "ehr"
    }
    into = {
        row["mrn"]: row["surviving_mrn"] for row in full["patient_event"] if row["surviving_mrn"]
    }
    assert into and any(survivor in into for survivor in into.values())
    for retired, survivor in into.items():
        assert person[retired] == person[survivor]
        assert survivor < retired


def test_clinic_keeps_old_contact_details(full: Data) -> None:
    """Some patients have several addresses and phones, never two from the same moment."""
    for table in ("patient_address", "patient_phone"):
        moments = [(row["patient_id"], row["updated_at"]) for row in full[table]]
        assert len(moments) == len(set(moments)), table
        assert len({patient for patient, _ in moments}) < len(moments), table


def test_systems_share_no_identifier(small: Data) -> None:
    """Only the answer key connects them."""
    mrns = {row["mrn"] for row in small["patient_event"]}
    patients = {row["patient_id"] for row in small["patient"]}
    assert not mrns & patients
    for table in TABLES:
        if table.source in SOURCES:
            assert not {column.name for column in table.columns} & {"person_id", "household_id"}


def test_nothing_is_dated_after_the_snapshot(full: Data) -> None:
    """Every date and time is on or before the last day."""
    for table in TABLES:
        for row in full[table.name]:
            for value in row.values():
                if isinstance(value, datetime):
                    value = value.date()
                if isinstance(value, date):
                    assert value <= settings.AS_OF, (table.name, row)


def test_contact_details_are_fictional(small: Data) -> None:
    """Emails, phones and postal codes are in ranges reserved or never assigned."""
    for row in [*small["patient_event"], *small["patient_email"]]:
        if row["email"]:
            assert row["email"].endswith(("@example.com", "@example.org", "@example.net"))
    for row in small["patient_event"]:
        assert row["phone"] is None or row["phone"][3:8] == "55501"
        assert row["postal_code"] is None or row["postal_code"].startswith("000")
    assert all(") 555-01" in row["phone_number"] for row in small["patient_phone"])


def test_full_size(full: Data) -> None:
    """People, records and their overlap fall in the documented ranges."""
    systems: dict[str, set[str]] = {}
    for row in full["person_record"]:
        systems.setdefault(row["person_id"], set()).add(row["system"])
    both = sum(len(found) == 2 for found in systems.values())
    assert 13_500 <= len(full["person"]) <= 15_500
    assert systems.keys() == {row["person_id"] for row in full["person"]}
    assert 0.32 <= both / len(systems) <= 0.38
    assert 11_000 <= len(_events(full)) <= 13_000
    assert 8_000 <= len(full["patient"]) <= 10_000
