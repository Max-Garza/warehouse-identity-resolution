# Warehouse identity resolution

A demonstration of matching people across two systems inside a data warehouse, with rules that are
written, tested and approved in a UI.

## Scenario: one patient, two systems

> **Status:** in progress. The fake source data is built. Loading it, matching, the golden records
> and the UI are not.

A made-up regional health system buys a group of outpatient clinics. Many patients have been
seen at both, but each side registered them separately and the two systems share no patient ID.
Staff cannot tell that the hospital's Elizabeth Moore and the clinic's Liz Moore are the same
person, so her history is split.

| | Hospital EHR (`ehr`) | Clinic practice management system (`clinic`) |
|---|---|---|
| Shape | Events: patient registered, updated or merged, modeled on HL7 ADT messages | Normalized (3NF) tables: patient, address, phone, email, race and sex |
| Patient ID | Medical record number (MRN) | Clinic patient ID |
| Typical problems | Duplicate registrations, placeholder birth dates, temporary newborn names | Old addresses, nicknames, former last names, missing race |

The demo finds the records that belong to the same person and builds a **golden record**: one row
per patient, with the latest details from either system and links to every original MRN and
clinic patient ID.

1. **Source:** a generator makes fake patients and the records each system holds about them.
2. **Warehouse:** both sources are loaded into a local DuckDB file.
3. **UI:** data stewards write matching rules in a Streamlit app, such as "same birth date, last
   name and phone, and a similar first name". They test a rule's effect on matches before
   submitting it, and someone other than the author must approve it.
4. **Transformation:** approved rules run in the warehouse as SQL and produce the golden records.
   The same rules and data always give the same result.

Two principles shape the rules:

- **A wrong match is worse than a missed one.** Mixing two patients' histories can cause harm, so
  uncertain pairs go to a person. Twins, and parents and children who share a name, are in the
  data to test this.
- **Sex and race only support a match.** They are often missing or recorded differently, and many
  people share them, so they can never justify a match by themselves.

All people and organizations are invented. Never load real patient data here: the apps have no
login and the published files have no access control.

## Layout

| Folder | Holds |
|---|---|
| [`_data-generation/`](_data-generation/README.md) | Generator for the fake source data and its answer key |
| [`data-ingestion/`](data-ingestion/README.md) | Source to warehouse |
| [`data-modeling/`](data-modeling/README.md) | dbt project: rules, matching and golden records |
| [`rules-ui/`](rules-ui/README.md) | Streamlit app: draft, test, approve and review rules |
| `scripts/` | The pipeline, the checks and GitHub branch protection |
| `docs/` | [Engineering standards](docs/engineering-standards.md), and what the [hospital](docs/sources/ehr.md) and [clinic](docs/sources/clinic.md) data holds |

Generated files go in `data/`, which git ignores.

## Setup

You need [git](https://git-scm.com/) and [`uv`](https://docs.astral.sh/uv/), which installs the
right Python version itself.

```sh
git clone https://github.com/Max-Garza/warehouse-identity-resolution.git
cd warehouse-identity-resolution
uv sync
uv run pre-commit install
```

Check that everything works, generate the source data, then run the pipeline:

```sh
uv run python scripts/check.py
uv run python -m data_generation generate
uv run python scripts/pipeline.py run
```

The pipeline loads the sources, builds and tests the models and, only if all of that succeeds,
publishes each mart to `data/published/` as Parquet.

## Workflow

1. Create a feature branch: `git switch -c <name>`.
2. Make the change. Follow the [engineering standards](docs/engineering-standards.md).
3. Run the check command. It changes no source files, and runs the whole pipeline on a small
   temporary data set. `uv run ruff format .` and `uv run ruff check --fix .` fix much of what it
   reports for Python.
4. Commit and open a pull request. CI runs the same check command.

The local hooks refuse commits on `main` and run the checks, but they can be skipped. What
actually protects `main` is a GitHub ruleset, applied once by a repository administrator
with the [`gh`](https://cli.github.com/) CLI:

```sh
uv run python scripts/protect_main.py
```

It requires one approving review. If you are the only maintainer, add `--approvals 0`.

## License

[MIT](LICENSE)
