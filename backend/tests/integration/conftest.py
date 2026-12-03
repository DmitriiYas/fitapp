"""Fixtures for tests against a real PostgreSQL database named by TEST_DATABASE_URL.

The database is migrated with Alembic once per run and emptied before every test.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings
from app.db import get_db
from app.main import create_app

BACKEND_DIR = Path(__file__).resolve().parents[2]


def alembic_config(connection) -> Config:
    """Return an Alembic config that migrates over `connection`."""
    config = Config(str(BACKEND_DIR / 'alembic.ini'))
    config.attributes['connection'] = connection
    return config


@pytest.fixture(scope='session')
def test_database_url() -> str:
    """URL of the database the integration tests may wipe."""
    url = os.environ.get('TEST_DATABASE_URL')
    if url:
        return url
    message = 'TEST_DATABASE_URL is not set; integration tests need PostgreSQL.'
    # In CI a missing database must fail the run, not quietly skip half the tests.
    if os.environ.get('CI'):
        pytest.fail(message)
    pytest.skip(message)


@pytest.fixture(scope='session')
def engine(test_database_url) -> Iterator[Engine]:
    """Engine on an empty schema migrated to the newest revision, once per run."""
    engine = create_engine(test_database_url)
    with engine.begin() as connection:
        connection.execute(text('DROP SCHEMA public CASCADE; CREATE SCHEMA public'))
        command.upgrade(alembic_config(connection), 'head')
    yield engine
    engine.dispose()


@pytest.fixture
def db_session_factory(engine) -> sessionmaker[Session]:
    """Session factory on freshly emptied tables."""
    with engine.begin() as connection:
        connection.execute(text('TRUNCATE users, sessions RESTART IDENTITY CASCADE'))
    return sessionmaker(bind=engine, expire_on_commit=False)


@pytest.fixture
def settings(test_database_url) -> Settings:
    """Settings with defaults only, ignoring any local .env file."""
    return Settings(_env_file=None, database_url=test_database_url, session_cookie_secure=True)


@pytest.fixture
def app(db_session_factory, settings):
    """The real application, wired to the test database and settings."""
    app = create_app()

    def test_db() -> Iterator[Session]:
        with db_session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    app.dependency_overrides[get_settings] = lambda: settings
    return app


@pytest.fixture
def make_client(app):
    """Return a factory of clients; each has its own cookie jar, like a separate browser."""

    def make() -> TestClient:
        # https, because the session cookie is Secure and httpx won't send it over http.
        return TestClient(app, base_url='https://testserver')

    return make


@pytest.fixture
def client(make_client) -> TestClient:
    """One browser-like client."""
    return make_client()
