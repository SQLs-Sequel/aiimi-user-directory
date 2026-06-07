"""Application configuration.

Values can be overridden with environment variables so the same code runs
locally, in tests, and in any deployment without edits:

    DATABASE_PATH   path to the SQLite file (defaults to backend/users.db)
    CORS_ORIGINS    comma-separated list of allowed front-end origins
"""
from __future__ import annotations

import os
from pathlib import Path

# backend/  (two levels up from this file: app/config.py -> app -> backend)
BACKEND_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = str(BACKEND_DIR / "users.db")

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


class Settings:
    def __init__(self) -> None:
        self.database_path: str = os.getenv("DATABASE_PATH", DEFAULT_DB_PATH)

        origins = os.getenv("CORS_ORIGINS")
        self.cors_origins: list[str] = (
            [o.strip() for o in origins.split(",") if o.strip()]
            if origins
            else list(DEFAULT_CORS_ORIGINS)
        )


settings = Settings()
