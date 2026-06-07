"""Pydantic models and validation.

The API speaks camelCase (``firstName``, ``jobTitle`` …) so it reads
naturally from the TypeScript front end, while the Python code stays
snake_case. ``alias_generator=to_camel`` + ``populate_by_name=True`` gives
us both with no manual mapping.

Phone and email validation lives here (the "bonus" acceptance criteria).
"""
from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, field_validator
from pydantic.alias_generators import to_camel

# UK numbers normalise to 0 followed by 9–10 digits (10–11 digits total),
# e.g. 07889 984447 -> 07889984447.
_PHONE_RE = re.compile(r"^0\d{9,10}$")
# Pragmatic email pattern — deliberately not the full RFC 5322 grammar,
# which rejects almost nothing useful and accepts plenty that bounces.
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def normalise_phone(raw: str) -> str:
    """Strip formatting and convert +44 / 0044 prefixes to a leading 0."""
    digits = re.sub(r"[\s\-()]", "", raw)
    if digits.startswith("+44"):
        digits = "0" + digits[3:]
    elif digits.startswith("0044"):
        digits = "0" + digits[4:]
    return digits


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class UserCreate(CamelModel):
    first_name: str
    last_name: str
    job_title: str
    phone: str
    email: str

    @field_validator("first_name", "last_name", "job_title", mode="before")
    @classmethod
    def _required_text(cls, value: object) -> str:
        if value is None:
            raise ValueError("This field is required")
        text = str(value).strip()
        if not text:
            raise ValueError("This field cannot be empty")
        return text

    @field_validator("phone")
    @classmethod
    def _validate_phone(cls, value: str) -> str:
        value = str(value).strip()
        if not _PHONE_RE.match(normalise_phone(value)):
            raise ValueError("Enter a valid UK phone number, e.g. 07123 456789")
        return value  # store exactly as the user typed it

    @field_validator("email")
    @classmethod
    def _validate_email(cls, value: str) -> str:
        value = str(value).strip()
        if not _EMAIL_RE.match(value):
            raise ValueError("Enter a valid email address")
        return value


class User(UserCreate):
    """A persisted user — everything in UserCreate plus the database id."""

    id: int
