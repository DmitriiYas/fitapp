"""Routes for registering, logging in and logging out."""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Response, status

from app.accounts import EmailAlreadyRegistered, InvalidCredentials, TooYoungToRegister
from app.api.dependencies import AccountServiceDep, SessionTokenDep, SettingsDep
from app.config import Settings
from app.schemas import ErrorResponse, LoginRequest, RegisterRequest, UserResponse

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post(
    '/register',
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_409_CONFLICT: {'model': ErrorResponse, 'description': 'E-mail taken'},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {'description': 'Invalid form or under age'},
    },
)
def register(body: RegisterRequest, accounts: AccountServiceDep) -> UserResponse:
    """Create an account. The user logs in separately afterwards."""
    try:
        user = accounts.register(
            email=body.email,
            password=body.password,
            birth_date=body.birth_date,
            today=datetime.now(UTC).date(),
        )
    except EmailAlreadyRegistered as error:
        raise HTTPException(status.HTTP_409_CONFLICT, 'E-mail already registered.') from error
    except TooYoungToRegister as error:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, 'You must be at least the minimum age.'
        ) from error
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
