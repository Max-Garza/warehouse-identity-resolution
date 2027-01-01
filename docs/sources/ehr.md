# Hospital electronic health record (EHR)

<!-- Generated: edit the generator, then run `uv run python -m data_generation docs`. -->

## What it is

The hospital's patient registrations, as a feed of events modeled on HL7 ADT messages. Each event except a merge carries the patient's full details at that moment, so the latest event holds the current ones. The feed covers 2021-01-01 to 2026-11-30.

## How records come to be

Staff register a patient on the first visit and may update the details on later ones. Babies born in the hospital are registered before they have a name. When staff find two records for one person, they merge the newer into the older.

## Known limitations

- One person can have several records.
- First names can be nicknames.
- Names can be misspelled.
- Last names can be out of date after someone changes theirs.
- The day and month of a birth date can be swapped.
- Sex is occasionally recorded wrongly.
- Race can differ from what the same person reported elsewhere.
- Address, phone, email, sex and race can be missing.
- Addresses can be out of date.
- Phone numbers can be out of date, and households often share one.
- Some newborns keep a temporary name, such as `BABY BOY`, with `A` or `B` for twins.
- An unknown birth date is recorded as 1900-01-01.
- Messages can arrive after later events of the same patient.
- A message can be delivered twice.

## Tables

Files are in `data/landing/ehr/` after running the generator.

### patient_event

One row per message received. An event delivered twice has two messages. Key: `message_id`.

| Column | Type | Description |
|---|---|---|
| `message_id` | text | Identifier of the delivery; later deliveries have higher ids. |
| `event_id` | text | Identifier of the event; repeated when it is delivered again. |
| `event_type` | text | registered, updated or merged. |
| `event_at` | timestamp | When it happened in the hospital. |
| `received_at` | timestamp | When the message arrived; not always in event order. |
| `mrn` | text | Medical record number the event is about. |
| `surviving_mrn` | text | For a merge, the record that replaces this one; otherwise empty. |
| `first_name` | text | First name, in capitals. |
| `last_name` | text | Last name, in capitals. |
| `birth_date` | date | Date of birth; 1900-01-01 when it was not known. |
| `sex` | text | F, M or U for unknown. |
| `race` | text | One or more races separated by semicolons. |
| `address_line` | text | Street address, abbreviated and in capitals. |
| `city` | text | Town, in capitals. |
| `state` | text | State code. |
| `postal_code` | text | Postal code. |
| `phone` | text | Ten digits. |
| `email` | text | Email address. |
