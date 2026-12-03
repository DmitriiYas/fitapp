"""Database tables. Every change here needs a matching Alembic migration."""

from datetime import date, datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

EMAIL_MAX_LENGTH = 320
USERS_EMAIL_UNIQUE = 'uq_users_email'


class Base(DeclarativeBase):
    """Base class of all tables."""


class User(Base):
    """A registered account. `email` is stored lower-cased so it is unique ignoring case."""

    __tablename__ = 'users'
    __table_args__ = (UniqueConstraint('email', name=USERS_EMAIL_UNIQUE),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    email: Mapped[str] = mapped_column(String(EMAIL_MAX_LENGTH))
    password_hash: Mapped[str] = mapped_column(String(255))
    birth_date: Mapped[date]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class LoginSession(Base):
    """A logged-in browser. Only a hash of the cookie token is stored, never the token."""

    __tablename__ = 'sessions'
    __table_args__ = (UniqueConstraint('token_hash', name='uq_sessions_token_hash'),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    token_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
