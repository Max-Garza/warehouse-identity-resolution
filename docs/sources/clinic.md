# Clinic practice management system

<!-- Generated: edit the generator, then run `uv run python -m data_generation docs`. -->

## What it is

The clinics' patient records, in normalized tables. The data is one snapshot taken on 2026-11-30. It shares no patient identifier with the hospital.

## How records come to be

Front desk staff create a record on the first visit, often under the name a patient goes by. They do not always ask whether details have changed. A new address or phone adds a row and keeps the old one. Duplicates are never merged.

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

## Tables

Files are in `data/landing/clinic/` after running the generator.

### patient

One row per patient record. Key: `patient_id`.

| Column | Type | Description |
|---|---|---|
| `patient_id` | text | Identifier of the patient record. |
| `first_name` | text | First name, or what the patient goes by. |
| `last_name` | text | Last name. |
| `birth_date` | date | Date of birth. |
| `sex_code` | text | Refers to sex. |
| `created_at` | timestamp | When the record was created. |
| `updated_at` | timestamp | When the patient was last seen. |

### patient_address

Addresses a patient has given; the latest is current. Key: `address_id`.

| Column | Type | Description |
|---|---|---|
| `address_id` | text | Row identifier. |
| `patient_id` | text | Refers to patient. |
| `address_line` | text | Street address as typed. |
| `postal_code` | text | Refers to postal_code. |
| `updated_at` | timestamp | When the value was recorded. |

### patient_phone

Phone numbers a patient has given; the latest is current. Key: `phone_id`.

| Column | Type | Description |
|---|---|---|
| `phone_id` | text | Row identifier. |
| `patient_id` | text | Refers to patient. |
| `phone_number` | text | Formatted phone number. |
| `updated_at` | timestamp | When the value was recorded. |

### patient_email

A patient's email address, if given. Key: `patient_id`.

| Column | Type | Description |
|---|---|---|
| `patient_id` | text | Refers to patient. |
| `email` | text | Email address. |
| `updated_at` | timestamp | When the value was recorded. |

### patient_race

Each race a patient reported; none if they did not say. Key: `patient_id`, `race_code`.

| Column | Type | Description |
|---|---|---|
| `patient_id` | text | Refers to patient. |
| `race_code` | text | Refers to race. |
| `updated_at` | timestamp | When the value was recorded. |

### sex

Sex codes. Key: `sex_code`.

| Column | Type | Description |
|---|---|---|
| `sex_code` | text | Code. |
| `description` | text | Meaning. |

### race

Race codes. Key: `race_code`.

| Column | Type | Description |
|---|---|---|
| `race_code` | text | Code. |
| `description` | text | Meaning. |

### postal_code

The town each postal code belongs to. Key: `postal_code`.

| Column | Type | Description |
|---|---|---|
| `postal_code` | text | Postal code. |
| `city` | text | Town. |
| `state` | text | State code. |
