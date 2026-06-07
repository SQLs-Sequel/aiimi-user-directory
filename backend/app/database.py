"""SQLite connection management and schema.

A fresh connection is opened per request (see ``get_db`` in main.py) and
closed when the request finishes. SQLite handles this cheaply and it keeps
us clear of the cross-thread sharing issues you hit with a single global
connection under an ASGI server.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

# The UNIQUE index on LOWER(email) is what guarantees "duplicates are
# rejected" at the storage layer — even if two requests race past the
# application-level check, the database will still refuse the second insert.
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name  TEXT NOT NULL,
    job_title  TEXT NOT NULL,
    phone      TEXT NOT NULL,
    email      TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_unique
    ON users (LOWER(email));

CREATE INDEX IF NOT EXISTS idx_users_names
    ON users (last_name, first_name);
"""


def connect(db_path: str) -> sqlite3.Connection:
    """Open a connection with row access by column name."""
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Create tables and indexes if they do not already exist."""
    conn.executescript(SCHEMA)
    conn.commit()
