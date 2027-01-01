"""Write hospital registrations as a feed of messages, one per patient event."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta

from data_generation import names, settings
from data_generation.people import Address
from data_generation.randomness import Stream
from data_generation.registrations import Registration, Snapshot, problems, snapshot

_CLOSE = datetime.combine(settings.AS_OF, time(23, 59, 59))
_EMPTY = dict.fromkeys(
    (
        *("first_name", "last_name", "birth_date", "sex", "race", "address_line", "city"),
        *("state", "postal_code", "phone", "email"),
    )
)


@dataclass(eq=False)
class _Event:
    registration: Registration
    event_type: str
    at: datetime
    details: dict
    survivor: Registration | None = None


def address_line(address: Address) -> str:
    """Return an address as the hospital types it: capitals and abbreviations."""
    parts = (
        str(address.number),
        address.street.upper(),
        names.STREET_TYPES[address.street_type],
        address.unit.upper() if address.unit else None,
    )
    return " ".join(filter(None, parts))


def _details(shown: Snapshot) -> dict:
    address = shown.address
    return {
        "first_name": shown.first.upper(),
        "last_name": shown.last.upper(),
        "birth_date": shown.birth_date,
        "sex": shown.sex or "U",
        "race": "; ".join(shown.races) if shown.races else None,
        "address_line": address_line(address) if address else None,
        "city": names.TOWNS[address.postal_code].upper() if address else None,
        "state": names.STATE if address else None,
        "postal_code": address.postal_code if address else None,
        "phone": shown.phone,
        "email": shown.email,
    }


def _merges(draw: Stream, records: list[Registration]) -> list[_Event]:
    """Merge a person's duplicates, the newest first, each into the one before it."""
    if len(records) == 1 or not draw.chance(settings.DUPLICATE_MERGED):
        return []
    merges: list[_Event] = []
    for survivor, retired in reversed(list(zip(records, records[1:], strict=False))):
        last = max([retired.visits[-1].at, *(event.at for event in merges)])
        at = last + timedelta(days=draw.between(1, 60), seconds=draw.between(0, 3600))
        if at > _CLOSE:
            return merges
        merges.append(_Event(retired, "merged", at, dict(_EMPTY), survivor))
    return merges


def _deliveries(
    draw: Stream, per_record: list[list[_Event]]
) -> list[tuple[datetime, _Event, str | None]]:
    """Return when each event's message arrived, and what was wrong with the delivery."""
    messages = []
    for events in per_record:
        problem = None
        for index, event in enumerate(events):
            # Two late messages in a row would arrive in order again.
            may_be_late = problem is None and index + 1 < len(events)
            received = event.at + timedelta(seconds=draw.between(1, 60))
            problem = None
            if may_be_late and draw.chance(settings.LATE_MESSAGE):
                late = events[index + 1].at + timedelta(minutes=draw.between(5, 360))
                if late <= _CLOSE:
                    received, problem = late, "late_message"
            messages.append((received, event, problem))
            if draw.chance(settings.REDELIVERED_MESSAGE):
                again = received + timedelta(hours=draw.between(1, 48))
                if again <= _CLOSE:
                    messages.append((again, event, "redelivered_message"))
    return messages


def ehr_tables(
    seed: int, people: list[list[Registration]]
) -> tuple[dict[str, list[dict]], dict[str, list[dict]]]:
    """Build the message feed and its part of the answer key.

    Args:
        seed: Seed for every draw.
        people: Each person's registrations, the original first.

    Returns:
        The source table, then the ``person_record`` and ``problem`` rows.
    """
    draw = Stream(seed, "ehr")
    merges = {event.registration: event for records in people for event in _merges(draw, records)}
    registrations = sorted(
        (record for records in people for record in records),
        key=lambda record: (record.visits[0].at, record.person.person_id),
    )
    mrns = {record: f"M{index + 100001}" for index, record in enumerate(registrations)}

    per_record = []
    for record in registrations:
        events = [
            _Event(
                record,
                "updated" if index else "registered",
                visit.at,
                _details(snapshot(record, visit)),
            )
            for index, visit in enumerate(record.visits)
        ]
        if record in merges:
            events.append(merges[record])
        per_record.append(events)
    in_order = sorted(
        (event for events in per_record for event in events),
        key=lambda event: (event.at, mrns[event.registration]),
    )
    event_ids = {event: f"E{index + 1:07}" for index, event in enumerate(in_order)}

    rows, notes = [], []

    def note(problem: str, key: str, record_id: str) -> None:
        notes.append(
            {"problem": problem, "source": "ehr", "key_column": key, "record_id": record_id}
        )

    messages = sorted(
        _deliveries(draw, per_record), key=lambda message: (message[0], event_ids[message[1]])
    )
    for index, (received, event, problem) in enumerate(messages):
        message_id = f"MSG{index + 1:07}"
        rows.append(
            {
                "message_id": message_id,
                "event_id": event_ids[event],
                "event_type": event.event_type,
                "event_at": event.at,
                "received_at": received,
                "mrn": mrns[event.registration],
                "surviving_mrn": mrns[event.survivor] if event.survivor else None,
                **event.details,
            }
        )
        if problem:
            note(problem, "message_id", message_id)
    for record in registrations:
        for problem in problems(record):
            note(problem, "mrn", mrns[record])
    identities = [
        {"person_id": record.person.person_id, "system": "ehr", "record_id": mrns[record]}
        for record in registrations
    ]
    return {"patient_event": rows}, {"person_record": identities, "problem": notes}
