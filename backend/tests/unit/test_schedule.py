"""The starter schedule every new account gets until the setup screen exists (KAN-6)."""

from datetime import date, time

from app.schedule import STARTER_GYM, starter_training_days


def test_the_starter_schedule_is_today_and_two_and_four_days_later():
    sunday = date(2026, 12, 20)

    days = starter_training_days(sunday)

    assert [day.weekday for day in days] == [7, 2, 4]  # Sun, Tue, Thu
    assert {(day.start_time, day.gym) for day in days} == {(time(18, 0), STARTER_GYM)}
