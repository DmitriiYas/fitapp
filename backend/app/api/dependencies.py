"""Shared FastAPI dependencies: settings, the services and the logged-in user."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.accounts import AccountService
from app.config import Settings, get_settings
from app.db import get_db
from app.models import User
from app.schedule import ScheduleService
from app.workouts import WorkoutService

SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_account_service(
    db: Annotated[Session, Depends(get_db)], settings: SettingsDep
) -> AccountService:
    """Build the account service for this request."""
    return AccountService(db, settings)


AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]


def get_workout_service(db: Annotated[Session, Depends(get_db)]) -> WorkoutService:
    """Build the workout service for this request."""
    return WorkoutService(db)


WorkoutServiceDep = Annotated[WorkoutService, Depends(get_workout_service)]


def get_session_token(request: Request, settings: SettingsDep) -> str | None:
    """Return the session cookie's token, or None when there is no cookie."""
    return request.cookies.get(settings.session_cookie_name)


SessionTokenDep = Annotated[str | None, Depends(get_session_token)]


def get_current_user(token: SessionTokenDep, accounts: AccountServiceDep) -> User:
    """Return the logged-in user, or answer 401 when the session is missing or expired."""
    user = accounts.find_logged_in_user(token, now=datetime.now(UTC)) if token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail='Not logged in.')
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def get_schedule_service(db: Annotated[Session, Depends(get_db)]) -> ScheduleService:
    """Build the schedule service for this request."""
    return ScheduleService(db)


ScheduleServiceDep = Annotated[ScheduleService, Depends(get_schedule_service)]
