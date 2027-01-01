"""Every number that shapes the data: size, household make-up and recording errors.

Rates are probabilities, not quotas, so what is seen in the data varies a little with the seed.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date

DEFAULT_SEED = 42
START = date(2021, 1, 1)
AS_OF = date(2026, 11, 30)
MIN_SCALE = 0.01
MAX_SCALE = 10.0

# Households at full scale, and what they are made of.
HOUSEHOLDS = 6000
HOUSEHOLD_KINDS = (("single", 35), ("couple", 25), ("family", 40))
SECOND_PARENT = 0.8
BIRTHS = (1, 3)
TWINS = 0.06
NAMESAKE = 0.08
OTHER_LAST_NAME = 0.2
MULTIPLE_RACES = 0.06

# Changes in people's lives during the window.
MOVED = 0.25
NEW_PHONE = 0.12
MARRIED_NAME = 0.25
SHARED_PHONE = 0.2

# Which systems know a person.
SYSTEMS = (("ehr", 40), ("clinic", 25), ("both", 35))
LATER_CONTACTS = (0, 3)
THIRD_REGISTRATION = 0.15

# Hospital only.
BORN_IN_HOSPITAL = 0.7
NEWBORN_NAMED_LATER = 0.75
DUPLICATE_MERGED = 0.5
LATE_MESSAGE = 0.03
REDELIVERED_MESSAGE = 0.01


@dataclass(frozen=True)
class SystemRates:
    """How carefully one system records people.

    ``asks_again`` is the chance that a later visit refreshes name and contact details.
    ``missing`` is the chance that each field was never recorded.
    """

    duplicate: float
    nickname: float
    misspelled: float
    placeholder_birth_date: float
    swapped_birth_date: float
    different_sex: float
    different_race: float
    asks_again: float
    missing: Mapping[str, float]


EHR = SystemRates(
    duplicate=0.07,
    nickname=0.04,
    misspelled=0.03,
    placeholder_birth_date=0.015,
    swapped_birth_date=0.01,
    different_sex=0.004,
    different_race=0.03,
    asks_again=0.9,
    missing={"address": 0.03, "phone": 0.05, "email": 0.3, "sex": 0.01, "races": 0.12},
)
CLINIC = SystemRates(
    duplicate=0.03,
    nickname=0.2,
    misspelled=0.04,
    placeholder_birth_date=0.0,
    swapped_birth_date=0.015,
    different_sex=0.008,
    different_race=0.05,
    asks_again=0.5,
    missing={"address": 0.02, "phone": 0.04, "email": 0.2, "sex": 0.02, "races": 0.35},
)
