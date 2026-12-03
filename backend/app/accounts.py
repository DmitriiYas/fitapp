"""Use cases for accounts: register, log in, log out, find the logged-in user, change e-mail.

Plain application logic: it raises the errors below and leaves HTTP to the API layer.
"""

from datetime import date, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import Settings
from app.models import USERS_EMAIL_UNIQUE, LoginSession, User
from app.repositories import SessionRepository, UserRepository
from app.security import (
    hash_password,
    hash_session_token,
    new_session_token,
    verify_password,
)


class EmailAlreadyRegistered(Exception):
    """Another account already uses this e-mail."""


class TooYoungToRegister(Exception):
    """The user is younger than the configured minimum age (FR-1.5)."""


class InvalidCredentials(Exception):
    """Unknown e-mail or wrong password; deliberately not told apart."""


def normalize_email(email: str) -> str:
    """Return the form e-mails are stored and compared in."""
    return email.strip().lower()


def age_on(birth_date: date, today: date) -> int:
    """Return full years between `birth_date` and `today` (negative for a future date)."""
    had_birthday = (today.month, today.day) >= (birth_date.month, birth_date.day)
    return today.year - birth_date.year - (0 if had_birthday else 1)


class AccountService:
    """Account use cases over one database session. Each command commits its own work."""

    def __init__(self, db: Session, settings: Settings) -> None:
        self._db = db
        self._settings = settings
        self._users = UserRepository(db)
        self._sessions = SessionRepository(db)

    def register(self, *, email: str, password: str, birth_date: date, today: date) -> User:
        """Create an account and return it. Does not log the user in."""
        if age_on(birth_date, today) < self._settings.minimum_age_years:
            raise TooYoungToRegister
        user = User(
            email=normalize_email(email),
            password_hash=hash_password(password),
            birth_date=birth_date,
        )
        self._users.add(user)
        self._commit_checking_email()
        return user

    def log_in(self, *, email: str, password: str, now: datetime) -> str:
        """Start a session for valid credentials and return its cookie token."""
        user = self._users.find_by_email(normalize_email(email))
        if not verify_password(password, user.password_hash if user else None):
            raise InvalidCredentials
        token = new_session_token()
        # Nothing else removes expired rows; clearing them here keeps the table from growing.
        self._sessions.delete_expired(now=now)
        self._sessions.add(
            LoginSession(
                user_id=user.id,
                token_hash=hash_session_token(token),
                expires_at=now + self._settings.session_lifetime,
            )
        )
        self._db.commit()
        return token

    def log_out(self, token: str) -> None:
        """End the session with this token. Unknown tokens are ignored."""
        self._sessions.delete_by_token_hash(hash_session_token(token))
        self._db.commit()

    def find_logged_in_user(self, token: str, *, now: datetime) -> User | None:
        """Return the user an unexpired session token belongs to, or None."""
        return self._sessions.find_user_by_token_hash(hash_session_token(token), now=now)

    def change_email(self, user: User, new_email: str) -> None:
        """Give `user` a new e-mail address."""
        user.email = normalize_email(new_email)
        self._commit_checking_email()

    def _commit_checking_email(self) -> None:
        """Commit, turning a clash on the unique e-mail into EmailAlreadyRegistered.

        Relying on the constraint (not a lookup first) also covers two requests racing.
        """
        try:
            self._db.commit()
        except IntegrityError as error:
            self._db.rollback()
            if _violated_constraint(error) == USERS_EMAIL_UNIQUE:
                raise EmailAlreadyRegistered from error
            raise


def _violated_constraint(error: IntegrityError) -> str | None:
    """Return the name of the constraint PostgreSQL reported, if the driver gives one."""
    diagnostics = getattr(error.orig, 'diag', None)
    return getattr(diagnostics, 'constraint_name', None)
