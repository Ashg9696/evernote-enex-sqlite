#!/usr/bin/env python3
"""Stream-convert Evernote .enex XML exports into a searchable SQLite FTS5 database."""
import argparse
import glob
import os
import sqlite3
import xml.etree.ElementTree as ET


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        PRAGMA journal_mode = WAL;
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            title TEXT,
            created TEXT,
            updated TEXT,
            author TEXT,
            source_url TEXT,
            tags TEXT,
            content_enml TEXT
        );
        CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(title, tags, content_enml, content='notes', content_rowid='id');
    """)


def import_enex(input_path: str, db_path: str) -> int:
    files = [input_path] if os.path.isfile(input_path) else sorted(glob.glob(os.path.join(input_path, "**", "*.enex"), recursive=True))
    conn = sqlite3.connect(db_path)
    init_db(conn)
    total = 0
    with conn:
        for fp in files:
            rel = os.path.basename(fp)
            for _, el in ET.iterparse(fp, events=("end",)):
                if el.tag == "note":
                    title = el.findtext("title") or ""
                    created = el.findtext("created") or ""
                    updated = el.findtext("updated") or ""
                    content = el.findtext("content") or ""
                    tags = ",".join(t.text for t in el.findall("tag") if t.text)
                    na = el.find("note-attributes")
                    author = na.findtext("author") if na is not None else ""
                    source_url = na.findtext("source-url") if na is not None else ""
                    cur = conn.execute(
                        "INSERT INTO notes (source_file, title, created, updated, author, source_url, tags, content_enml) VALUES (?,?,?,?,?,?,?,?)",
                        (rel, title, created, updated, author or "", source_url or "", tags, content),
                    )
                    conn.execute(
                        "INSERT INTO notes_fts (rowid, title, tags, content_enml) VALUES (?,?,?,?)",
                        (cur.lastrowid, title, tags, content),
                    )
                    total += 1
                    el.clear()
    conn.close()
    return total


def main() -> None:
    ap = argparse.ArgumentParser(description="Convert Evernote .enex exports to SQLite + FTS5.")
    ap.add_argument("--input", default="enex", help="Directory containing .enex files or path to a single .enex file")
    ap.add_argument("--db", default="evernote_backup.sqlite3", help="Output SQLite database path")
    args = ap.parse_args()
    count = import_enex(args.input, args.db)
    print(f"Imported {count} notes into {args.db}")


if __name__ == "__main__":
    main()
