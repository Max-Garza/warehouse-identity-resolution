"""Build every source table and the answer key in memory. Touches no files."""

import hashlib

from data_generation import settings
from data_generation.clinic import clinic_tables
from data_generation.ehr import ehr_tables
from data_generation.people import Person, invent_people, lookalikes, value_on
from data_generation.randomness import Stream
from data_generation.registrations import register_people
from data_generation.tables import TABLES, Table

Data = dict[str, list[dict]]


def build(seed: int = settings.DEFAULT_SEED, scale: float = 1.0) -> Data:
    """Generate the data set.

    The same code, seed and scale always give the same result: nothing here reads the clock,
    the file system or the environment.

    Args:
        seed: Seed for every draw.
        scale: Size relative to the full data set of about 14,000 people.

    Returns:
        Rows by table name, each sorted by the table's key with columns in defined order.

    Raises:
        ValueError: If the scale is outside the supported range.
    """
    if not settings.MIN_SCALE <= scale <= settings.MAX_SCALE:
        raise ValueError(f"scale must be from {settings.MIN_SCALE} to {settings.MAX_SCALE}")
    people = invent_people(seed, scale)
    draw = Stream(seed, "systems")
    known = [(person, draw.weighted(settings.SYSTEMS)) for person in people]

    def patients(system: str) -> list[Person]:
        return [person for person, where in known if where in (system, "both")]

    ehr, ehr_answers = ehr_tables(
        seed, register_people(seed, "ehr", settings.EHR, patients("ehr"), maternity=True)
    )
    clinic, clinic_answers = clinic_tables(
        register_people(seed, "clinic", settings.CLINIC, patients("clinic"), maternity=False)
    )
    data = {
        **ehr,
        **clinic,
        **{name: ehr_answers[name] + clinic_answers[name] for name in ehr_answers},
        "person": [
            {
                "person_id": person.person_id,
                "household_id": person.household_id,
                "first_name": person.first,
                "last_name": value_on(person.lasts, settings.AS_OF),
                "birth_date": person.birth_date,
                "sex": person.sex,
            }
            for person in people
        ],
        "lookalike": lookalikes(people),
    }
    return {table.name: _shape(data[table.name], table) for table in TABLES}


def _shape(rows: list[dict], table: Table) -> list[dict]:
    names = [column.name for column in table.columns]
    ordered = sorted(rows, key=lambda row: tuple(row[name] for name in table.key))
    return [{name: row[name] for name in names} for row in ordered]


def digest(data: Data) -> str:
    """Return a fingerprint of the logical content: tables, columns, types and rows."""
    result = hashlib.sha256()
    for table in TABLES:
        columns = [(column.name, column.kind) for column in table.columns]
        result.update(repr((table.source, table.name, columns)).encode())
        for row in data[table.name]:
            result.update(repr(tuple(row.values())).encode())
    return result.hexdigest()
