"""Data access for users and login sessions. All SQL for these tables lives here."""

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import LoginSession, User


class UserRepository:
    """Reads and writes `users` rows. Callers commit."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, user: User) -> None:
        """Stage a new user; the unique e-mail is checked when the caller commits."""
        self._db.add(user)

    def find_by_email(self, email: str) -> User | None:
        """Return the user with this (already normalised) e-mail, or None."""
        return self._db.scalar(select(User).where(User.email == email))


class SessionRepository:
    """Reads and writes `sessions` rows. Callers commit."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, login_session: LoginSession) -> None:
        """Stage a new session row."""
        self._db.add(login_session)

    def find_user_by_token_hash(self, token_hash: str, *, now: datetime) -> User | None:
        """Return the owner of an unexpired session with this token hash, or None."""
        query = (
            select(User)
            .join(LoginSession, LoginSession.user_id == User.id)
            .where(LoginSession.token_hash == token_hash, LoginSession.expires_at > now)
        )
        return self._db.scalar(query)

    def delete_expired(self, *, now: datetime) -> None:
        """Delete every session that expired before `now`."""
        self._db.execute(delete(LoginSession).where(LoginSession.expires_at <= now))

    def delete_by_token_hash(self, token_hash: str) -> None:
        """Delete the session with this token hash, if there is one."""
        self._db.execute(delete(LoginSession).where(LoginSession.token_hash == token_hash))
