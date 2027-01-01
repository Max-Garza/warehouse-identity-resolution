# Rule UI

The Streamlit app where data stewards will draft, test, approve and review matching rules. The
pages are not built yet; this folder holds the helpers they will use.

| Module | Does |
|---|---|
| `session.py` | Loads data once per session, and saves an edited table in one step |
| `storage.py` | Writes a file only if nobody changed it since it was loaded |
| `published.py` | Reads the published marts, without opening the warehouse |

The app has no login and accepts connections from this machine only. The [app rules](CLAUDE.md)
apply to every page.
