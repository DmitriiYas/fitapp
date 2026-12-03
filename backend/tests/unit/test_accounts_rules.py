"""Unit tests for the plain rules in app.accounts (no database)."""

from app.accounts import normalize_email


def test_normalize_email_ignores_case_and_surrounding_space():
    assert normalize_email('  Ada@Example.COM ') == 'ada@example.com'
