"""Pools that invented people and places are drawn from.

First and last names are common ones, combined at random. Towns are invented and their postal
codes are in a range the United States does not assign.
"""


def _words(text: str) -> tuple[str, ...]:
    """Split a block of text into its words."""
    return tuple(text.split())


# First names, each with the nicknames people use for it.
FIRST_NAMES = {
    "F": {
        "Elizabeth": ("Liz", "Beth"),
        "Margaret": ("Maggie", "Peggy"),
        "Katherine": ("Kate", "Kathy"),
        "Patricia": ("Pat", "Trish"),
        "Jennifer": ("Jen",),
        "Susan": ("Sue",),
        "Deborah": ("Deb", "Debbie"),
        "Rebecca": ("Becky",),
        "Christina": ("Tina", "Chris"),
        "Alexandra": ("Alex",),
        "Samantha": ("Sam",),
        "Victoria": ("Vicky", "Tori"),
        "Jessica": ("Jess",),
        "Barbara": ("Barb",),
        "Theresa": ("Terry", "Tess"),
        "Abigail": ("Abby",),
        "Gabriela": ("Gaby",),
        "Isabella": ("Bella", "Izzy"),
        **dict.fromkeys(
            _words(
                """
                Aisha Alice Ana Carmen Chloe Diane Emma Fatima Grace Hannah Helen Ingrid Leila
                Linda Maria Mei Naomi Nia Olivia Priya Rosa Ruth Sofia Yuki
                """
            ),
            (),
        ),
    },
    "M": {
        "William": ("Bill", "Will"),
        "Robert": ("Bob", "Rob"),
        "Richard": ("Rick", "Rich"),
        "James": ("Jim", "Jimmy"),
        "John": ("Jack", "Johnny"),
        "Michael": ("Mike",),
        "Joseph": ("Joe",),
        "Thomas": ("Tom",),
        "Charles": ("Charlie", "Chuck"),
        "Edward": ("Ed", "Ted"),
        "Daniel": ("Dan", "Danny"),
        "Matthew": ("Matt",),
        "Christopher": ("Chris",),
        "Anthony": ("Tony",),
        "Benjamin": ("Ben",),
        "Samuel": ("Sam",),
        "Alexander": ("Alex",),
        "Nicholas": ("Nick",),
        "Gregory": ("Greg",),
        "Kenneth": ("Ken",),
        **dict.fromkeys(
            _words(
                """
                Ahmed Andre Carlos David Diego Eric Hassan Hugo Ivan Juan Kenji Kevin Liam Luis
                Marcus Mark Noah Omar Oscar Paul Peter Raj Victor Wei
                """
            ),
            (),
        ),
    },
}

LAST_NAMES = _words(
    """
        Adams Ahmed Alvarez Anderson Bailey Baker Barnes Bell Bennett Brooks Brown Bryant Butler
        Campbell Carter Castillo Chavez Chen Clark Coleman Collins Cook Cooper Cox Cruz Davis
        Diaz Edwards Evans Fisher Flores Ford Foster Garcia Gibson Gomez Gonzalez Graham Gray
        Green Griffin Hall Hamilton Harris Harrison Hassan Hayes Henderson Hernandez Hill Howard
        Hughes Hunt Jackson Jenkins Jensen Johnson Jones Jordan Kelly Khan Kim King Kowalski
        Kumar Lee Lewis Li Long Lopez Marshall Martin Martinez McDonald Mendoza Miller Mitchell
        Moore Morales Morgan Morris Murphy Murray Myers Nakamura Nelson Nguyen Novak Okafor
        Olson Ortiz Owens Palmer Parker Patel Patterson Perez Perry Peterson Phillips Powell
        Price Ramirez Ramos Reed Reyes Reynolds Rivera Roberts Robinson Rodriguez Rogers Rossi
        Ruiz Russell Sanchez Sanders Schmidt Scott Shaw Silva Simmons Singh Smith Stevens
        Stewart Sullivan Tanaka Taylor Thomas Thompson Torres Tran Turner Vargas Wagner Walker
        Wallace Wang Ward Washington Watson Webb West White Williams Wilson Wood Wright Yang
        Young
        """
)

RACES = (
    "White",
    "Black or African American",
    "Asian",
    "American Indian or Alaska Native",
    "Native Hawaiian or Pacific Islander",
)

STREETS = _words(
    """
        Alder Aspen Birch Bluff Cedar Chapel Cherry Chestnut Clover Creek Dogwood Elm Fern
        Forest Garden Grove Harbor Hawthorn Hickory Hill Juniper Lake Laurel Linden Locust
        Magnolia Maple Meadow Mill Mulberry Oak Orchard Park Pine Poplar Prairie Ridge River
        Spruce Summit Sycamore Valley Walnut Willow
        """
)
# Written in full by the clinic and shortened by the hospital.
STREET_TYPES = {
    "Street": "ST",
    "Avenue": "AVE",
    "Road": "RD",
    "Drive": "DR",
    "Lane": "LN",
    "Court": "CT",
}
STATE = "OH"
TOWNS = {
    "00011": "Millhaven",
    "00012": "Millhaven",
    "00013": "Millhaven",
    "00021": "Eastbrook",
    "00022": "Eastbrook",
    "00031": "Corbin Falls",
    "00032": "Corbin Falls",
    "00041": "Ashdale",
    "00051": "Port Linden",
    "00061": "Wexley",
    "00071": "Stonefield",
    "00081": "Larkspur",
}
EMAIL_DOMAINS = ("example.com", "example.org", "example.net")
