# Data modeling

The dbt project: staging, intermediate and mart models, with their tests and documentation.

## Layout

| Path | Holds |
|---|---|
| `models/staging/<source>/` | One view per source table, renamed and typed only |
| `models/intermediate/` | Logic shared by marts |
| `models/marts/` | Tables for people and tools to read; only these are published |
| `seeds/` | Small tables kept in git that people maintain, such as matching rules |
| `macros/` | Shared SQL |
| `tests/` | Project rules, and in `tests/build/` checks that need a finished build |

Folders appear with their first file.

## Conventions

- Describe every mart and mart column, and test each key and each reference between marts.
- Give every seed column types, and tests that stop a build on a bad row.
- Never read the clock: the same data must always give the same result.
- No dbt packages are used, so there is nothing to download.
- Published files have no access control. The demo publishes synthetic personal details only.

## Run dbt by hand

After `uv run python -m ingestion`, from this folder:

```sh
uv run python -m dbt.cli.main build --profiles-dir .
```

Use `python -m dbt.cli.main` rather than `dbt`: Windows Application Control can block the
`dbt.exe` launcher.
