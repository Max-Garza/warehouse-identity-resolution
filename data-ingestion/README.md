# Data ingestion

Loads source files into the warehouse, `data/warehouse.duckdb`:

```sh
uv run python -m ingestion
```

Each table is replaced with the content of its file, in schema `raw_<source>`, without
corrections or filtering. If any file is missing or unreadable, nothing changes.

## Add a source

Create `sources/<source>/source.yml`. `path` is a folder under `data/landing/` holding one Parquet
file per table:

```yaml
path: landing/<source>
tables:
  - <table>
```

Only Parquet files are supported. Another kind of source needs a change to the loader in
`src/ingestion/`.
