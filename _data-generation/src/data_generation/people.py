"""Invented households: who people really are, and how their details change over time."""

from dataclasses import dataclass
from datetime import date, timedelta

from data_generation import names, settings
from data_generation.randomness import Stream


@dataclass(frozen=True)
class Address:
    """A home address. The postal code determines the town."""

    number: int
    street: str
    street_type: str
    unit: str | None
    postal_code: str


type History[Value] = tuple[tuple[date, Value], ...]


@dataclass(frozen=True)
class Person:
    """One real person. Each history lists values with the day they began, oldest first."""

    person_id: str
    household_id: str
    first: str
    lasts: History[str]
    birth_date: date
    sex: str
    races: tuple[str, ...]
    addresses: History[Address]
    phones: History[str]
    email: str
    # "A" or "B" for twins.
    birth_order: str | None = None


def value_on[Value](history: History[Value], day: date) -> Value:
    """Return the value in force on a day."""
    return [value for since, value in history if since <= day][-1]


def day_between(draw: Stream, first: date, last: date) -> date:
    """Return a day from first to last, both included."""
    return first + timedelta(days=draw.between(0, (last - first).days))


class _Town:
    """Draws people and contact details that no two households share by accident."""

    def __init__(self, seed: int) -> None:
        self.draw = Stream(seed, "people")
        self.people: list[Person] = []
        self.households = 0
        self._phones: set[str] = set()
        self._emails: dict[str, int] = {}

    def phone(self) -> str:
        """Return an unused number. Exchange 555-01xx is reserved for fiction."""
        while True:
            area = self.draw.between(2, 9) * 100 + self.draw.between(12, 99)
            number = f"{area}55501{self.draw.between(0, 99):02}"
            if number not in self._phones:
                self._phones.add(number)
                return number

    def email(self, first: str, last: str) -> str:
        """Return an unused address at a reserved example domain."""
        name = f"{first}.{last}".lower()
        count = self._emails[name] = self._emails.get(name, 0) + 1
        suffix = count if count > 1 else ""
        return f"{name}{suffix}@{self.draw.choice(names.EMAIL_DOMAINS)}"

    def address(self) -> Address:
        unit = f"Apt {self.draw.between(1, 40)}" if self.draw.chance(0.25) else None
        return Address(
            self.draw.between(1, 9999),
            self.draw.choice(names.STREETS),
            self.draw.choice(tuple(names.STREET_TYPES)),
            unit,
            self.draw.choice(tuple(names.TOWNS)),
        )

    def history[Value](self, chance: float, earlier: Value, later) -> History[Value]:
        """Return one value, or two with a change during the window."""
        if not self.draw.chance(chance):
            return ((date.min, earlier),)
        margin = timedelta(days=90)
        changed = day_between(self.draw, settings.START + margin, settings.AS_OF - margin)
        return ((date.min, earlier), (changed, later()))

    def first_name(self, sex: str, taken: set[str]) -> str:
        pool = [name for name in names.FIRST_NAMES[sex] if name not in taken]
        name = self.draw.choice(pool)
        taken.add(name)
        return name

    def races(self) -> tuple[str, ...]:
        count = 2 if self.draw.chance(settings.MULTIPLE_RACES) else 1
        return tuple(self.draw.sample(names.RACES, count))

    def add(self, **details: object) -> Person:
        person = Person(
            person_id=f"P{len(self.people) + 1:06}",
            household_id=f"H{self.households:06}",
            **details,
        )
        self.people.append(person)
        return person

    def household(self) -> None:
        """Add one household, sharing an address and often a phone."""
        draw = self.draw
        self.households += 1
        kind = draw.weighted(settings.HOUSEHOLD_KINDS)
        last = draw.choice(names.LAST_NAMES)
        addresses = self.history(settings.MOVED, self.address(), self.address)
        home_phone = self.phone()
        taken: set[str] = set()

        def adult(sex: str, born: date, partner: bool) -> Person:
            first = self.first_name(sex, taken)
            lasts: History[str] = ((date.min, last),)
            if partner and draw.chance(settings.OTHER_LAST_NAME):
                lasts = ((date.min, draw.choice(names.LAST_NAMES)),)
            elif partner:
                former = draw.choice([name for name in names.LAST_NAMES if name != last])
                lasts = self.history(settings.MARRIED_NAME, former, lambda: last)
                if len(lasts) == 1:
                    lasts = ((date.min, last),)
            own = home_phone if draw.chance(settings.SHARED_PHONE) else self.phone()
            return self.add(
                first=first,
                lasts=lasts,
                birth_date=born,
                sex=sex,
                races=self.races(),
                addresses=addresses,
                phones=self.history(settings.NEW_PHONE, own, self.phone),
                email=self.email(first, lasts[-1][1]),
            )

        earliest, latest = (1970, 1998) if kind == "family" else (1935, 2004)
        born = day_between(draw, date(earliest, 1, 1), date(latest, 12, 31))
        sex = draw.choice("FM")
        adults = [adult(sex, born, partner=False)]
        if kind == "couple" or (kind == "family" and draw.chance(settings.SECOND_PARENT)):
            near = born + timedelta(days=draw.between(-1500, 1500))
            adults.append(adult("F" if sex == "M" else "M", near, partner=True))
        if kind == "family":
            self._children(adults, last, taken)

    def _children(self, parents: list[Person], last: str, taken: set[str]) -> None:
        draw = self.draw
        grown = date(max(parent.birth_date.year for parent in parents) + 19, 1, 1)
        contact = draw.choice(parents)
        for birth in range(draw.between(*settings.BIRTHS)):
            born = day_between(draw, max(grown, date(2005, 1, 1)), settings.AS_OF)
            twins = draw.chance(settings.TWINS)
            races = self.races()
            for order in ("A", "B") if twins else (None,):
                sex = draw.choice("FM")
                namesake = next(
                    (p for p in parents if p.sex == sex and p.lasts == ((date.min, last),)), None
                )
                junior = birth == 0 and not twins and draw.chance(settings.NAMESAKE)
                self.add(
                    first=namesake.first if junior and namesake else self.first_name(sex, taken),
                    lasts=((date.min, last),),
                    birth_date=born,
                    sex=sex,
                    races=races,
                    addresses=parents[0].addresses,
                    phones=contact.phones,
                    email=contact.email,
                    birth_order=order,
                )


def invent_people(seed: int, scale: float) -> list[Person]:
    """Invent every household.

    Args:
        seed: Seed for every draw.
        scale: Size relative to the full data set.

    Returns:
        The people, household by household.
    """
    town = _Town(seed)
    for _ in range(max(round(settings.HOUSEHOLDS * scale), 1)):
        town.household()
    return town.people


def lookalikes(people: list[Person]) -> list[dict]:
    """List pairs of different people who are easy to confuse: twins and namesakes."""
    households: dict[str, list[Person]] = {}
    for person in people:
        households.setdefault(person.household_id, []).append(person)
    rows = []
    for members in households.values():
        for index, one in enumerate(members):
            for other in members[index + 1 :]:
                kind = None
                if one.birth_order and other.birth_order and one.birth_date == other.birth_date:
                    kind = "twins"
                elif (one.first, one.lasts[-1][1]) == (other.first, other.lasts[-1][1]):
                    kind = "same_name"
                if kind:
                    rows.append(
                        {"kind": kind, "person_id": one.person_id, "other_id": other.person_id}
                    )
    return rows
