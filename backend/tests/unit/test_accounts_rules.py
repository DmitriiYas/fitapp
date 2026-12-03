"""Unit tests for the plain rules in app.accounts (no database)."""

from datetime import date

import pytest

from app.accounts import age_on, normalize_email


@pytest.mark.parametrize(
    ('birth_date', 'today', 'expected'),
    [
        (date(2010, 6, 15), date(2026, 6, 15), 16),
        (date(2010, 6, 15), date(2026, 6, 14), 15),
        (date(2010, 6, 15), date(2026, 12, 31), 16),
        (date(2008, 2, 29), date(2024, 2, 28), 15),
        (date(2008, 2, 29), date(2024, 2, 29), 16),
        (date(2030, 1, 1), date(2026, 1, 1), -4),
    ],
)
def test_age_on_counts_full_years(birth_date, today, expected):
    assert age_on(birth_date, today) == expected


def test_normalize_email_ignores_case_and_surrounding_space():
    assert normalize_email('  Ada@Example.COM ') == 'ada@example.com'
