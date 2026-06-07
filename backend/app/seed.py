"""Seed the database from the provided dataset on first run.

The seed records are run through ``UserCreate`` so the same validation that
guards the API also guards what we ship — if the dataset were malformed,
startup would fail loudly rather than storing junk.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from . import repository as repo
from .models import UserCreate

SEED_FILE = Path(__file__).resolve().parent / "data" / "seed_users.json"


def load_seed_users() -> list[dict]:
    with open(SEED_FILE, encoding="utf-8") as handle:
        return json.load(handle)


def seed_if_empty(conn: sqlite3.Connection, users: list[dict]) -> int:
    """Insert seed users only when the table is empty. Returns rows inserted."""
    count = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    if count:
        return 0

    inserted = 0
    for raw in users:
        try:
            repo.create_user(conn, UserCreate(**raw))
            inserted += 1
        except repo.DuplicateUserError:
            continue  # defensive; the provided dataset has no duplicates
    return inserted
