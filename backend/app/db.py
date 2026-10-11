"""Database engine and sessions. Tables are created only by Alembic migrations, never here."""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Base class of every table model."""


def make_session_factory(database_url: str) -> sessionmaker[Session]:
    """A session factory bound to a new engine for `database_url`."""
    return sessionmaker(bind=make_engine(database_url))


def make_engine(database_url: str) -> Engine:
    """An engine for `database_url`; SQLite connections may be used from FastAPI's worker threads."""
    if database_url.startswith('sqlite'):
        return create_engine(database_url, connect_args={'check_same_thread': False})
    return create_engine(database_url)


def session_scope(factory: sessionmaker[Session]) -> Iterator[Session]:
    """One session per request: committed on success, rolled back on any error."""
    with factory() as session, session.begin():
        yield session
