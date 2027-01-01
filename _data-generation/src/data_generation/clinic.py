"""Write clinic registrations as normalized tables."""

from data_generation import names
from data_generation.people import Address
from data_generation.registrations import Registration, problems, snapshot

SEX_CODES = {"F": "1", "M": "2", None: "9"}
RACE_CODES = {race: f"R{index + 1}" for index, race in enumerate(names.RACES)}


def address_line(address: Address) -> str:
    """Return an address as the clinic types it: in full."""
    line = f"{address.number} {address.street} {address.street_type}"
    return f"{line}, {address.unit}" if address.unit else line


def phone_number(phone: str) -> str:
    """Return ten digits the way the clinic's screens format them."""
    return f"({phone[:3]}) {phone[3:6]}-{phone[6:]}"


def clinic_tables(
    people: list[list[Registration]],
) -> tuple[dict[str, list[dict]], dict[str, list[dict]]]:
    """Build the clinic's tables and their part of the answer key.

    A new address or phone adds a row, so the latest ``updated_at`` is the current one.

    Args:
        people: Each person's registrations, the original first.

    Returns:
        The source tables, then the ``person_record`` and ``problem`` rows.
    """
    tables: dict[str, list[dict]] = {
        "patient": [],
        "patient_address": [],
        "patient_phone": [],
        "patient_email": [],
        "patient_race": [],
        "sex": [
            {"sex_code": "1", "description": "Female"},
            {"sex_code": "2", "description": "Male"},
            {"sex_code": "9", "description": "Unknown"},
        ],
        "race": [{"race_code": code, "description": race} for race, code in RACE_CODES.items()],
        "postal_code": [
            {"postal_code": code, "city": city, "state": names.STATE}
            for code, city in names.TOWNS.items()
        ],
    }
    registrations = sorted(
        (record for records in people for record in records),
        key=lambda record: (record.visits[0].at, record.person.person_id),
    )
    identities, notes = [], []
    for index, record in enumerate(registrations):
        patient_id = f"C{index + 1:06}"
        shown = [(visit.at, snapshot(record, visit)) for visit in record.visits]
        first_seen, last_seen = shown[0][0], shown[-1][0]
        latest = shown[-1][1]
        tables["patient"].append(
            {
                "patient_id": patient_id,
                "first_name": latest.first,
                "last_name": latest.last,
                "birth_date": latest.birth_date,
                "sex_code": SEX_CODES[latest.sex],
                "created_at": first_seen,
                "updated_at": last_seen,
            }
        )
        address = phone = None
        for at, details in shown:
            if details.address and details.address != address:
                address = details.address
                tables["patient_address"].append(
                    {
                        "address_id": f"A{len(tables['patient_address']) + 1:06}",
                        "patient_id": patient_id,
                        "address_line": address_line(address),
                        "postal_code": address.postal_code,
                        "updated_at": at,
                    }
                )
            if details.phone and details.phone != phone:
                phone = details.phone
                tables["patient_phone"].append(
                    {
                        "phone_id": f"T{len(tables['patient_phone']) + 1:06}",
                        "patient_id": patient_id,
                        "phone_number": phone_number(phone),
                        "updated_at": at,
                    }
                )
        if latest.email:
            tables["patient_email"].append(
                {"patient_id": patient_id, "email": latest.email, "updated_at": first_seen}
            )
        for race in latest.races or ():
            tables["patient_race"].append(
                {
                    "patient_id": patient_id,
                    "race_code": RACE_CODES[race],
                    "updated_at": first_seen,
                }
            )
        identities.append(
            {"person_id": record.person.person_id, "system": "clinic", "record_id": patient_id}
        )
        notes += [
            {
                "problem": problem,
                "source": "clinic",
                "key_column": "patient_id",
                "record_id": patient_id,
            }
            for problem in problems(record)
        ]
    return tables, {"person_record": identities, "problem": notes}
