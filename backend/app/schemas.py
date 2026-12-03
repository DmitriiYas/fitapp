"""Request and response bodies of the JSON API."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# NIST SP 800-63B: at least 8 characters; the upper bound keeps hashing cheap to request.
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128


class RequestBody(BaseModel):
    """Base of request bodies: an unknown field is an error, not silently dropped."""

    model_config = ConfigDict(extra='forbid')


class RegisterRequest(RequestBody):
    """Sign-up form."""

    email: EmailStr
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)
    # FR-1.5: only people aged 16 or older may register. No birth date is collected or stored.
    confirms_age_16_or_older: Literal[True] = Field(
        description='Must be true: the user confirms being 16 or older.'
    )


class LoginRequest(RequestBody):
    """Login form."""

    email: EmailStr
    password: str = Field(max_length=PASSWORD_MAX_LENGTH)


class UpdateMeRequest(RequestBody):
    """Changes to the logged-in user's own account."""

    email: EmailStr


class UserResponse(BaseModel):
    """An account as the API shows it. Never includes the password hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


class ErrorResponse(BaseModel):
    """Body of every 4xx answer raised by our handlers."""

    detail: str
