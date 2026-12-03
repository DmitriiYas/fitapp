"""Unit tests for the settings module."""

from datetime import timedelta

import pytest
from pydantic import ValidationError

from app.config import Settings


def test_settings_require_a_database_url(monkeypatch):
    monkeypatch.delenv('DATABASE_URL', raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_refuse_an_empty_database_url(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', '')
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_read_the_environment(monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'postgresql+psycopg://u@h/db')
    monkeypatch.setenv('SESSION_LIFETIME_HOURS', '2')
    settings = Settings(_env_file=None)
    assert settings.database_url == 'postgresql+psycopg://u@h/db'
    assert settings.session_lifetime == timedelta(hours=2)
    assert settings.session_cookie_secure is True
