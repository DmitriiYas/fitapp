"""Routes for registering, logging in and logging out."""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Response, status

from app.accounts import EmailAlreadyRegistered, InvalidCredentials
from app.api.dependencies import (
    AccountServiceDep,
    ScheduleServiceDep,
    SessionTokenDep,
    SettingsDep,
)
from app.config import Settings
from app.schedule import starter_training_days
from app.schemas import ErrorResponse, LoginRequest, RegisterRequest, UserResponse

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post(
    '/register',
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_409_CONFLICT: {'model': ErrorResponse, 'description': 'E-mail taken'},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            'description': 'Invalid form, or the age confirmation is not true'
        },
    },
)
def register(
    body: RegisterRequest, accounts: AccountServiceDep, schedule: ScheduleServiceDep
) -> UserResponse:
    """Create an account with the starter schedule. The user logs in separately afterwards."""
    try:
        user = accounts.register(email=body.email, password=body.password)
    except EmailAlreadyRegistered as error:
        raise HTTPException(status.HTTP_409_CONFLICT, 'E-mail already registered.') from error
    # Temporary until the setup screen (KAN-6): without a schedule a new account has no workout
    # to open. "Today" is the UTC day, so a sign-up just after local midnight in Istanbul
    # (UTC+3) starts the schedule on the day before.
    schedule.set_training_days(user, starter_training_days(datetime.now(UTC).date()))
    return UserResponse.model_validate(user)


@router.post(
    '/login',
    status_code=status.HTTP_204_NO_CONTENT,
    responses={status.HTTP_401_UNAUTHORIZED: {'model': ErrorResponse}},
)
def log_in(
    body: LoginRequest,
    response: Response,
    previous_token: SessionTokenDep,
    accounts: AccountServiceDep,
    settings: SettingsDep,
) -> None:
    """Check e-mail and password and set the session cookie.

    A session this browser already had is ended, so the cookie it replaces stops working.
    """
    try:
        token = accounts.log_in(email=body.email, password=body.password, now=datetime.now(UTC))
    except InvalidCredentials as error:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, 'Wrong e-mail or password.') from error
    if previous_token:
        accounts.log_out(previous_token)
    _set_session_cookie(response, token, settings)


@router.post('/logout', status_code=status.HTTP_204_NO_CONTENT)
def log_out(
    response: Response, token: SessionTokenDep, accounts: AccountServiceDep, settings: SettingsDep
) -> None:
    """End the current session and clear the cookie. Safe to call when not logged in."""
    if token:
        accounts.log_out(token)
    response.delete_cookie(
        settings.session_cookie_name,
        secure=settings.session_cookie_secure,
        httponly=True,
        samesite='lax',
    )


def _set_session_cookie(response: Response, token: str, settings: Settings) -> None:
    """Attach the session cookie; JavaScript cannot read it (HttpOnly)."""
    response.set_cookie(
        settings.session_cookie_name,
        token,
        max_age=int(settings.session_lifetime.total_seconds()),
        secure=settings.session_cookie_secure,
        httponly=True,
        samesite='lax',
    )
