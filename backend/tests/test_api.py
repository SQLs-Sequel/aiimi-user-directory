"""API tests covering every acceptance criterion (including both bonuses).

Each test gets an isolated, freshly-seeded SQLite file via the ``client``
fixture, so tests never interfere with each other or with the dev database.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def client(tmp_path):
    app = create_app(str(tmp_path / "test.db"))
    with TestClient(app) as test_client:  # `with` triggers startup -> seeding
        yield test_client


# --- health & seeding -------------------------------------------------------

def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_database_is_seeded(client):
    response = client.get("/api/users")
    assert response.status_code == 200
    assert len(response.json()) == 12


# --- search: "after 2 characters, matches are suggested" --------------------

def test_search_requires_two_characters(client):
    assert client.get("/api/users/search", params={"q": ""}).json() == []
    assert client.get("/api/users/search", params={"q": "w"}).json() == []


def test_search_matches_on_last_name(client):
    results = client.get("/api/users/search", params={"q": "wa"}).json()
    names = {(u["firstName"], u["lastName"]) for u in results}
    assert ("Phil", "Walker") in names
    assert ("Phillipa", "Walker") in names
    assert ("Hayley", "Walker-Smith") in names


def test_search_matches_on_first_name(client):
    results = client.get("/api/users/search", params={"q": "dav"}).json()
    first_names = {u["firstName"] for u in results}
    assert "David" in first_names
    assert len(results) >= 2  # two Davids in the dataset


def test_search_is_case_insensitive(client):
    upper = client.get("/api/users/search", params={"q": "SMITH"}).json()
    lower = client.get("/api/users/search", params={"q": "smith"}).json()
    assert {u["id"] for u in upper} == {u["id"] for u in lower}
    assert len(upper) >= 2


# --- "after a user selects a match, all fields are returned" ----------------

def test_get_user_returns_all_fields(client):
    first = client.get("/api/users").json()[0]
    response = client.get(f"/api/users/{first['id']}")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"id", "firstName", "lastName", "jobTitle", "phone", "email"}
    assert body["email"] == first["email"]


def test_get_unknown_user_is_404(client):
    assert client.get("/api/users/999999").status_code == 404


# --- "user can add to the dataset" + "new searches return new info" ---------

def test_create_user_then_findable_in_search(client):
    payload = {
        "firstName": "Susan",
        "lastName": "Kim",
        "jobTitle": "Developer",
        "phone": "07775 357959",
        "email": "skim@test.com",
    }
    created = client.post("/api/users", json=payload)
    assert created.status_code == 201, created.text
    assert created.json()["id"]

    results = client.get("/api/users/search", params={"q": "ki"}).json()
    assert any(u["lastName"] == "Kim" for u in results)


# --- bonus: duplicates are rejected -----------------------------------------

def test_duplicate_email_is_rejected(client):
    payload = {
        "firstName": "Phil",
        "lastName": "Walker",
        "jobTitle": "Senior QA",
        "phone": "07889 984447",
        "email": "pwalker@test.com",  # already seeded
    }
    assert client.post("/api/users", json=payload).status_code == 409


def test_duplicate_email_check_is_case_insensitive(client):
    payload = {
        "firstName": "Someone",
        "lastName": "Else",
        "jobTitle": "Tester",
        "phone": "07889 984447",
        "email": "PWALKER@test.com",
    }
    assert client.post("/api/users", json=payload).status_code == 409


# --- bonus: phone and email validation --------------------------------------

def test_invalid_email_is_rejected(client):
    payload = {
        "firstName": "Ada",
        "lastName": "Lovelace",
        "jobTitle": "Engineer",
        "phone": "07123 456789",
        "email": "not-an-email",
    }
    assert client.post("/api/users", json=payload).status_code == 422


def test_invalid_phone_is_rejected(client):
    payload = {
        "firstName": "Ada",
        "lastName": "Lovelace",
        "jobTitle": "Engineer",
        "phone": "12345",
        "email": "ada@test.com",
    }
    assert client.post("/api/users", json=payload).status_code == 422


def test_international_plus44_phone_is_accepted(client):
    payload = {
        "firstName": "Ada",
        "lastName": "Lovelace",
        "jobTitle": "Engineer",
        "phone": "+44 7123 456789",
        "email": "ada@test.com",
    }
    response = client.post("/api/users", json=payload)
    assert response.status_code == 201, response.text


def test_blank_required_field_is_rejected(client):
    payload = {
        "firstName": "   ",
        "lastName": "Lovelace",
        "jobTitle": "Engineer",
        "phone": "07123 456789",
        "email": "ada@test.com",
    }
    assert client.post("/api/users", json=payload).status_code == 422
