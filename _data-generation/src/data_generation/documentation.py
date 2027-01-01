"""Build each source system's document from the table definitions and notes about the source."""

from dataclasses import dataclass
from pathlib import Path

from data_generation.tables import TABLES

REGENERATE = "uv run python -m data_generation docs"
FOLDER = "docs/sources"


@dataclass(frozen=True)
class Source:
    """What the table definitions cannot say about one source system.

    ``limitations`` is keyed by the problem names used in the answer key.
    """

    file: str
    title: str
    system: str
    records: str
    limitations: dict[str, str]


_SHARED = {
    "duplicate_registration": "One person can have several records.",
    "nickname": "First names can be nicknames.",
    "misspelled_name": "Names can be misspelled.",
    "former_last_name": "Last names can be out of date after someone changes theirs.",
    "swapped_birth_date": "The day and month of a birth date can be swapped.",
    "different_sex": "Sex is occasionally recorded wrongly.",
    "different_race": "Race can differ from what the same person reported elsewhere.",
    "missing_value": "Address, phone, email, sex and race can be missing.",
    "old_address": "Addresses can be out of date.",
    "old_phone": "Phone numbers can be out of date, and households often share one.",
}

SOURCES: dict[str, Source] = {
    "ehr": Source(
        file="ehr.md",
        title="Hospital electronic health record (EHR)",
        system=(
            "The hospital's patient registrations, as a feed of events modeled on HL7 ADT "
            "messages. Each event except a merge carries the patient's full details at that "
            "moment, so the latest event holds the current ones. The feed covers 2021-01-01 to "
            "2026-11-30."
        ),
        records=(
            "Staff register a patient on the first visit and may update the details on later "
            "ones. Babies born in the hospital are registered before they have a name. When "
            "staff find two records for one person, they merge the newer into the older."
        ),
        limitations={
            **_SHARED,
            "temporary_name": (
                "Some newborns keep a temporary name, such as `BABY BOY`, with `A` or `B` for "
                "twins."
            ),
            "placeholder_birth_date": "An unknown birth date is recorded as 1900-01-01.",
            "late_message": "Messages can arrive after later events of the same patient.",
            "redelivered_message": "A message can be delivered twice.",
        },
    ),
    "clinic": Source(
        file="clinic.md",
        title="Clinic practice management system",
        system=(
            "The clinics' patient records, in normalized tables. The data is one snapshot taken "
            "on 2026-11-30. It shares no patient identifier with the hospital."
        ),
        records=(
            "Front desk staff create a record on the first visit, often under the name a patient "
            "goes by. They do not always ask whether details have changed. A new address or "
            "phone adds a row and keeps the old one. Duplicates are never merged."
        ),
        limitations=_SHARED,
    ),
}


def render(name: str) -> str:
    """Return the Markdown document of one source."""
    source = SOURCES[name]
    lines = [
        f"# {source.title}",
        "",
        f"<!-- Generated: edit the generator, then run `{REGENERATE}`. -->",
        "",
        "## What it is",
        "",
        source.system,
        "",
        "## How records come to be",
        "",
        source.records,
        "",
        "## Known limitations",
        "",
        *(f"- {text}" for text in source.limitations.values()),
        "",
        "## Tables",
        "",
        f"Files are in `data/landing/{name}/` after running the generator.",
    ]
    for table in (table for table in TABLES if table.source == name):
        lines += [
            "",
            f"### {table.name}",
            "",
            f"{table.description} Key: {', '.join(f'`{column}`' for column in table.key)}.",
            "",
            "| Column | Type | Description |",
            "|---|---|---|",
            *(f"| `{c.name}` | {c.kind} | {c.description} |" for c in table.columns),
        ]
    return "\n".join(lines) + "\n"


def documents(root: Path) -> dict[Path, str]:
    """Return the text of every source's document by its path."""
    return {root / FOLDER / source.file: render(name) for name, source in SOURCES.items()}


def stale(root: Path) -> list[Path]:
    """Return the documents that are missing or differ from what would be generated."""
    return [
        path
        for path, text in documents(root).items()
        if not path.is_file() or path.read_text(encoding="utf-8") != text
    ]


def write_documents(root: Path) -> list[Path]:
    """Write every out-of-date document and return the ones written."""
    changed = stale(root)
    texts = documents(root)
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(texts[path], encoding="utf-8", newline="\n")
    return changed
