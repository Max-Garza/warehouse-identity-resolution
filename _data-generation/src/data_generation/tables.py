"""The source tables: the one definition of their columns, used for data and documentation."""

from collections.abc import Mapping
from dataclasses import dataclass

SOURCES = ("ehr", "clinic")
ANSWER_KEY = "answer_key"


@dataclass(frozen=True)
class Column:
    """One column. ``kind`` is text, integer, boolean, date or timestamp."""

    name: str
    kind: str
    description: str


@dataclass(frozen=True)
class Table:
    """One source table; rows are sorted by ``key`` before writing."""

    source: str
    name: str
    description: str
    columns: tuple[Column, ...]
    key: tuple[str, ...]


def _table(source: str, name: str, description: str, key: str, *columns: str) -> Table:
    """Build a table from ``name:kind:description`` column texts."""
    parsed = tuple(Column(*column.split(":", 2)) for column in columns)
    return Table(source, name, description, parsed, tuple(key.split()))


_UPDATED = "updated_at:timestamp:When the value was recorded."
_PATIENT = "patient_id:text:Refers to patient."

TABLES: tuple[Table, ...] = (
    _table(
        "ehr",
        "patient_event",
        "One row per message received. An event delivered twice has two messages.",
        "message_id",
        "message_id:text:Identifier of the delivery; later deliveries have higher ids.",
        "event_id:text:Identifier of the event; repeated when it is delivered again.",
        "event_type:text:registered, updated or merged.",
        "event_at:timestamp:When it happened in the hospital.",
        "received_at:timestamp:When the message arrived; not always in event order.",
        "mrn:text:Medical record number the event is about.",
        "surviving_mrn:text:For a merge, the record that replaces this one; otherwise empty.",
        "first_name:text:First name, in capitals.",
        "last_name:text:Last name, in capitals.",
        "birth_date:date:Date of birth; 1900-01-01 when it was not known.",
        "sex:text:F, M or U for unknown.",
        "race:text:One or more races separated by semicolons.",
        "address_line:text:Street address, abbreviated and in capitals.",
        "city:text:Town, in capitals.",
        "state:text:State code.",
        "postal_code:text:Postal code.",
        "phone:text:Ten digits.",
        "email:text:Email address.",
    ),
    _table(
        "clinic",
        "patient",
        "One row per patient record.",
        "patient_id",
        "patient_id:text:Identifier of the patient record.",
        "first_name:text:First name, or what the patient goes by.",
        "last_name:text:Last name.",
        "birth_date:date:Date of birth.",
        "sex_code:text:Refers to sex.",
        "created_at:timestamp:When the record was created.",
        "updated_at:timestamp:When the patient was last seen.",
    ),
    _table(
        "clinic",
        "patient_address",
        "Addresses a patient has given; the latest is current.",
        "address_id",
        "address_id:text:Row identifier.",
        _PATIENT,
        "address_line:text:Street address as typed.",
        "postal_code:text:Refers to postal_code.",
        _UPDATED,
    ),
    _table(
        "clinic",
        "patient_phone",
        "Phone numbers a patient has given; the latest is current.",
        "phone_id",
        "phone_id:text:Row identifier.",
        _PATIENT,
        "phone_number:text:Formatted phone number.",
        _UPDATED,
    ),
    _table(
        "clinic",
        "patient_email",
        "A patient's email address, if given.",
        "patient_id",
        _PATIENT,
        "email:text:Email address.",
        _UPDATED,
    ),
    _table(
        "clinic",
        "patient_race",
        "Each race a patient reported; none if they did not say.",
        "patient_id race_code",
        _PATIENT,
        "race_code:text:Refers to race.",
        _UPDATED,
    ),
    _table(
        "clinic",
        "sex",
        "Sex codes.",
        "sex_code",
        "sex_code:text:Code.",
        "description:text:Meaning.",
    ),
    _table(
        "clinic",
        "race",
        "Race codes.",
        "race_code",
        "race_code:text:Code.",
        "description:text:Meaning.",
    ),
    _table(
        "clinic",
        "postal_code",
        "The town each postal code belongs to.",
        "postal_code",
        "postal_code:text:Postal code.",
        "city:text:Town.",
        "state:text:State code.",
    ),
    _table(
        ANSWER_KEY,
        "person",
        "Every real person, with their true details at the end of the data.",
        "person_id",
        "person_id:text:True identity.",
        "household_id:text:Who they live with.",
        "first_name:text:First name.",
        "last_name:text:Current last name.",
        "birth_date:date:Date of birth.",
        "sex:text:F or M.",
    ),
    _table(
        ANSWER_KEY,
        "person_record",
        "Which records belong to the same real person.",
        "system record_id",
        "person_id:text:True identity.",
        "system:text:ehr or clinic.",
        "record_id:text:mrn or patient_id.",
    ),
    _table(
        ANSWER_KEY,
        "lookalike",
        "Pairs of different people who are easy to confuse.",
        "person_id other_id",
        "kind:text:twins, or same_name for a parent and child.",
        "person_id:text:One person.",
        "other_id:text:The other person.",
    ),
    _table(
        ANSWER_KEY,
        "problem",
        "Each record or message with something wrong, as the data ends.",
        "problem source record_id",
        "problem:text:Which problem.",
        "source:text:Source system.",
        "key_column:text:Column that holds the identifier: mrn, patient_id or message_id.",
        "record_id:text:The identifier.",
    ),
)

BY_NAME: Mapping[str, Table] = {table.name: table for table in TABLES}
