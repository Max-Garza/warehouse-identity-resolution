"""How a system comes to know a person: registrations, later visits and the errors made.

Both systems share this logic and differ only in their rates. Each then writes the result in its
own shape.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from data_generation import names, settings
from data_generation.people import Address, Person, day_between, value_on
from data_generation.randomness import Stream
from data_generation.settings import SystemRates

PLACEHOLDER_BIRTH_DATE = date(1900, 1, 1)


@dataclass(frozen=True)
class Errors:
    """What one registration gets wrong about a person, every time it is shown."""

    nickname: str | None = None
    # Which name is misspelled ("first" or "last"), and where.
    misspelled: tuple[str, int] | None = None
    birth_date: date | None = None
    sex: str | None = None
    races: tuple[str, ...] | None = None
    missing: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Visit:
    """A moment the system recorded someone. Details are as they were on ``known_on``."""

    at: datetime
    known_on: date
    temporary_name: str | None = None


@dataclass(eq=False)
class Registration:
    """One record of a person in one system."""

    person: Person
    errors: Errors
    visits: list[Visit]
    duplicate: bool = False


@dataclass(frozen=True)
class Snapshot:
    """A person's details as one visit recorded them; None means not recorded."""

    first: str
    last: str
    birth_date: date
    sex: str | None
    races: tuple[str, ...] | None
    address: Address | None
    phone: str | None
    email: str | None


def misspell(text: str, position: int) -> str:
    """Swap two neighboring letters after the first, or drop one if they are the same."""
    if len(text) < 3:
        return text + text[-1]
    index = 1 + position % (len(text) - 2)
    one, two = text[index], text[index + 1]
    return text[:index] + ("" if one == two else two) + one + text[index + 2 :]


def snapshot(registration: Registration, visit: Visit) -> Snapshot:
    """Return what a visit recorded, errors included."""
    person, errors = registration.person, registration.errors
    first = errors.nickname or person.first
    last = value_on(person.lasts, visit.known_on)
    if errors.misspelled:
        which, position = errors.misspelled
        first = misspell(first, position) if which == "first" else first
        last = misspell(last, position) if which == "last" else last
    values = {
        "sex": errors.sex or person.sex,
        "races": errors.races or person.races,
        "address": value_on(person.addresses, visit.known_on),
        "phone": value_on(person.phones, visit.known_on),
        "email": person.email,
    }
    return Snapshot(
        first=visit.temporary_name or first,
        last=last,
        birth_date=errors.birth_date or person.birth_date,
        **{name: None if name in errors.missing else value for name, value in values.items()},
    )


def problems(registration: Registration) -> list[str]:
    """Name everything wrong with a registration as its latest visit left it."""
    person, errors, visit = registration.person, registration.errors, registration.visits[-1]
    shown = snapshot(registration, visit)
    named = visit.temporary_name is None
    today = settings.AS_OF
    found = {
        "duplicate_registration": registration.duplicate,
        "temporary_name": not named,
        "nickname": named and errors.nickname is not None,
        "misspelled_name": errors.misspelled is not None
        and (named or errors.misspelled[0] == "last"),
        "former_last_name": value_on(person.lasts, visit.known_on) != value_on(person.lasts, today),
        "placeholder_birth_date": errors.birth_date == PLACEHOLDER_BIRTH_DATE,
        "swapped_birth_date": errors.birth_date not in (None, PLACEHOLDER_BIRTH_DATE),
        "different_sex": shown.sex not in (None, person.sex),
        "different_race": shown.races not in (None, person.races),
        "missing_value": bool(errors.missing),
        "old_address": shown.address not in (None, value_on(person.addresses, today)),
        "old_phone": shown.phone not in (None, value_on(person.phones, today)),
    }
    return [name for name, present in found.items() if present]


class _Desk:
    """The registration desk of one system."""

    def __init__(self, seed: int, system: str, rates: SystemRates, maternity: bool) -> None:
        self.draw = Stream(seed, f"registrations:{system}")
        self.rates = rates
        self.maternity = maternity

    def errors(self, person: Person) -> Errors:
        draw, rates = self.draw, self.rates
        nicknames = names.FIRST_NAMES[person.sex][person.first]
        nickname = draw.chance(rates.nickname)
        misspelled = draw.chance(rates.misspelled)
        born = person.birth_date
        birth_date = None
        if draw.chance(rates.placeholder_birth_date):
            birth_date = PLACEHOLDER_BIRTH_DATE
        elif draw.chance(rates.swapped_birth_date) and born.day <= 12 and born.day != born.month:
            swapped = date(born.year, born.day, born.month)
            # Nobody can register with a birth date that is still to come.
            birth_date = swapped if swapped <= max(born, settings.START) else None
        other_races = [race for race in names.RACES if race not in person.races]
        return Errors(
            nickname=draw.choice(nicknames) if nickname and nicknames else None,
            misspelled=(draw.choice(("first", "last")), draw.between(0, 9)) if misspelled else None,
            birth_date=birth_date,
            sex={"F": "M", "M": "F"}[person.sex] if draw.chance(rates.different_sex) else None,
            races=(draw.choice(other_races),) if draw.chance(rates.different_race) else None,
            missing=frozenset(
                [name for name, chance in rates.missing.items() if draw.chance(chance)]
            ),
        )

    def at(self, day: date) -> datetime:
        """Return a moment in the working day."""
        return datetime.combine(day, time(8)) + timedelta(seconds=self.draw.between(0, 36000))

    def register(self, person: Person, after: date | None = None) -> Registration | None:
        """Register someone, after a given day for a duplicate.

        Returns:
            The registration, or None if no day is left for a duplicate.
        """
        draw = self.draw
        errors = self.errors(person)
        temporary = None
        if (
            self.maternity
            and after is None
            and person.birth_date >= settings.START
            and draw.chance(settings.BORN_IN_HOSPITAL)
        ):
            day = person.birth_date
            temporary = " ".join(
                filter(None, ("Baby", {"F": "Girl", "M": "Boy"}[person.sex], person.birth_order))
            )
        else:
            earliest = max(settings.START, person.birth_date)
            if after is not None:
                earliest = max(earliest, after + timedelta(days=1))
            if earliest > settings.AS_OF:
                return None
            day = day_between(draw, earliest, settings.AS_OF)

        visits = [Visit(self.at(day), day, temporary)]
        if temporary:
            named = day + timedelta(days=draw.between(2, 30))
            if named > settings.AS_OF or not draw.chance(settings.NEWBORN_NAMED_LATER):
                return Registration(person, errors, visits)
            visits.append(Visit(self.at(named), named))
            day = named
        days = {
            day_between(draw, day, settings.AS_OF)
            for _ in range(draw.between(*settings.LATER_CONTACTS))
        }
        for later in sorted(days - {day}):
            asked = draw.chance(self.rates.asks_again)
            visits.append(Visit(self.at(later), later if asked else visits[-1].known_on))
        return Registration(person, errors, visits, duplicate=after is not None)


def register_people(
    seed: int, system: str, rates: SystemRates, people: Iterable[Person], *, maternity: bool
) -> list[list[Registration]]:
    """Register people in one system, some of them more than once.

    Args:
        seed: Seed for every draw.
        system: Name of the system.
        rates: How carefully it records people.
        people: Who it knows.
        maternity: Whether babies are born there, and first recorded without a name.

    Returns:
        Each person's registrations, the original first.
    """
    desk = _Desk(seed, system, rates, maternity)
    result = []
    for person in people:
        records = [desk.register(person)]
        for chance in (rates.duplicate, settings.THIRD_REGISTRATION):
            if not desk.draw.chance(chance):
                break
            again = desk.register(person, after=records[-1].visits[0].at.date())
            if again is None:
                break
            records.append(again)
        result.append(records)
    return result
