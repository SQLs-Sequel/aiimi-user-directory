"""FastAPI application factory and routes.

Endpoints (all under /api):
    GET  /api/health             liveness probe
    GET  /api/users              list everyone (handy for debugging)
    GET  /api/users/search?q=    type-ahead: matches on first OR last name
    GET  /api/users/{id}         full record for one user
    POST /api/users              create a user (validated, duplicates rejected)
"""
from __future__ import annotations

import sqlite3
from contextlib import asynccontextmanager
from typing import Iterator

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware

from . import repository as repo
from .config import settings
from .database import connect, init_db
from .models import User, UserCreate
from .seed import load_seed_users, seed_if_empty

# Minimum characters before the server will run a search. The front end
# enforces the same rule; doing it here too keeps the API honest on its own.
MIN_SEARCH_CHARS = 2


def get_db(request: Request) -> Iterator[sqlite3.Connection]:
    """Per-request connection, closed when the request finishes."""
    conn = connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = connect(app.state.db_path)
    try:
        init_db(conn)
        seed_if_empty(conn, load_seed_users())
    finally:
        conn.close()
    yield


def create_app(db_path: str | None = None) -> FastAPI:
    app = FastAPI(
        title="aiimi User Directory API",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.db_path = db_path or settings.database_path

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/users", response_model=list[User])
    def list_all(db: sqlite3.Connection = Depends(get_db)) -> list[dict]:
        return [dict(row) for row in repo.list_users(db)]

    # NOTE: declared before /api/users/{user_id} so "search" isn't treated
    # as an id.
    @app.get("/api/users/search", response_model=list[User])
    def search(
        q: str = Query("", description="Search term (min 2 characters)"),
        db: sqlite3.Connection = Depends(get_db),
    ) -> list[dict]:
        term = q.strip()
        if len(term) < MIN_SEARCH_CHARS:
            return []
        return [dict(row) for row in repo.search_users(db, term)]

    @app.get("/api/users/{user_id}", 
        response_model=User,
        responses={
            404: {
            "description": "User not found",
            "content": {
                "application/json": {
                    "example": {"detail": "User not found"}
                }
            },
            }
        })
    def get_one(
        user_id: int, db: sqlite3.Connection = Depends(get_db)
    ) -> dict:
        row = repo.get_user(db, user_id)
        if row is None:
            raise HTTPException(status_code=404, detail="User not found")
        return dict(row)

    @app.post(
        "/api/users",
        response_model=User,
        status_code=status.HTTP_201_CREATED,
        responses={
            status.HTTP_409_CONFLICT: {
                "description": "User already exists",
                "content": {
                    "application/json": {
                        "example": {
                            "detail": "A user with this email already exists"
                        }
                    }
                },
            }
        },
    )
    def create(
        payload: UserCreate,
        db: sqlite3.Connection = Depends(get_db),
    ) -> dict:
        try:
            row = repo.create_user(db, payload)
        except repo.DuplicateUserError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists",
            )

        return dict(row)

    return app


# Module-level app for `uvicorn app.main:app`.
app = create_app()
