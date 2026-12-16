# Evernote `.enex` Analyzer & SQLite FTS5 Converter

Zero-dependency Python utilities for auditing and converting massive **Evernote (`.enex`)** XML exports with `iterparse` constant-memory streaming:

- `analizar.py`: Audits `.enex` folders (`enex/` vs `enex_papelera/`), counting note tags, ENML HTML elements, `--en-*` inline styles, task metadata, and link schemes without loading gigabytes of XML into RAM.
- `enex_to_sqlite.py`: Streams `.enex` exports into a local **SQLite WAL + FTS5 full-text search** database (`notes` + `notes_fts`).

## Usage
```powershell
python enex_to_sqlite.py --input ./my_exports --db notes.sqlite3
python analizar.py
```
