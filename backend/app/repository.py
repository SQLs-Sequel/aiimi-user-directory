"""Data-access layer.

"""
from __future__ import annotations

import sqlite3

from .models import UserCreate

# Columns selected for a full user record, in one place so every query agrees.
_COLUMNS = "id, first_name, last_name, job_title, phone, email"


class DuplicateUserError(Exception):
    """Raised when a user with the same email already exists."""


def _escape_like(term: str) -> str:
    """Escape LIKE wildcards so a literal % or _ in a name is matched literally."""
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search_users(conn: sqlite3.Connection, query: str) -> list[sqlite3.Row]:
    """Case-insensitive partial match on first OR last name."""
    pattern = f"%{_escape_like(query)}%"
    cursor = conn.execute(
        f"""
        SELECT {_COLUMNS}
          FROM users
         WHERE first_name LIKE ? ESCAPE '\\'
            OR last_name  LIKE ? ESCAPE '\\'
      ORDER BY first_name COLLATE NOCASE, last_name COLLATE NOCASE
        """,
        (pattern, pattern),
    )
    return cursor.fetchall()


def get_user(conn: sqlite3.Connection, user_id: int) -> sqlite3.Row | None:
    cursor = conn.execute(
        f"SELECT {_COLUMNS} FROM users WHERE id = ?", (user_id,)
    )
    return cursor.fetchone()


def list_users(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(f"SELECT {_COLUMNS} FROM users ORDER BY id").fetchall()


def email_exists(conn: sqlite3.Connection, email: str) -> bool:
    cursor = conn.execute(
        "SELECT 1 FROM users WHERE LOWER(email) = LOWER(?) LIMIT 1", (email,)
    )
    return cursor.fetchone() is not None


def create_user(conn: sqlite3.Connection, user: UserCreate) -> sqlite3.Row:
    """Insert a user, rejecting duplicate emails (case-insensitive)."""
    if email_exists(conn, user.email):
        raise DuplicateUserError(user.email)
    try:
        cursor = conn.execute(
            """
            INSERT INTO users (first_name, last_name, job_title, phone, email)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user.first_name, user.last_name, user.job_title, user.phone, user.email),
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:  # unique index caught a race
        conn.rollback()
        raise DuplicateUserError(user.email) from exc

    row = get_user(conn, cursor.lastrowid)
    assert row is not None  # just inserted
    return row
