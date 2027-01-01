# Data generation

Python that generates fictional patient data as Parquet, as two systems would record it. The
data imitates real systems, including their mistakes. Every person, town and address is invented.

## Run it

```sh
uv run python -m data_generation generate
```

This invents about 14,500 people in 6,000 households and the 21,000 records two systems hold about
them from 2021-01-01 to 2026-11-30, in a few seconds. About a third of the people are in both.
`--scale 0.1` makes a smaller set and `--seed` a different one. The same code, seed and scale
always give the same data.

| Output | Holds |
|---|---|
| `data/landing/ehr/` | [Hospital registrations](../docs/sources/ehr.md), as a feed of events |
| `data/landing/clinic/` | [Clinic patient records](../docs/sources/clinic.md), as normalized tables |
| `data/answer_key/` | Who is really who, and everything wrong with each record, for scoring |

Pipelines must read only `data/landing/`. Each run replaces both folders.

## What is built in

- **No shared identifier** between the systems, and some people with several records in one.
- **Names:** nicknames, misspellings, former last names and newborns called `BABY GIRL`.
- **Birth dates:** placeholders, and days swapped with months.
- **Contact details:** old addresses and phones, missing values, and different formats per system.
- **Sex and race:** sometimes missing, sometimes recorded differently.
- **Events:** messages that arrive late or twice, and merges that can chain.
- **People who are easy to confuse:** twins, parents and children with the same name, and
  households that share a phone and email. The answer key lists the twins and namesakes.

## How it works

`people.py` invents the truth. `registrations.py` decides how each system came to know a person
and what it got wrong. `ehr.py` and `clinic.py` write that in each system's own shape.

## Change it

Rates and sizes are in [`settings.py`](src/data_generation/settings.py) and columns in
[`tables.py`](src/data_generation/tables.py). After a change:

1. Run `uv run python -m data_generation docs` to update the source documents.
2. Run the check command. It measures the problems, and fails if the data changed until you record
   the new fingerprint in [`test_determinism.py`](tests/test_determinism.py).
