# Rules for the app

- **Load once per session.** Read everything through one `load` function passed to
  `load_once`. Filtering and editing work on what is in memory. Never re-read on interaction,
  and never tell the user to restart the app; reloading the page starts a new session.
- **Save in bulk.** Edit through `bulk_editor`, which writes only when Save is pressed. Never
  write on each edit.
- **Never open the warehouse.** It blocks the pipeline. Read published marts with `published.py`.
- **Keep decisions pure.** Put them in their own modules, and keep the pages to reading, drawing
  and saving.

## Check the app

- Run it from the repository root, where `.streamlit/config.toml` keeps it on this machine.
- Test the pure modules directly, and the pages with `streamlit.testing.v1.AppTest`. It cannot
  type into an editable table, so test what a save writes through the pure functions.
- A check that needs published data takes the `build_dir` fixture and goes in `tests/build/`; the
  check command then runs it against a real build.
