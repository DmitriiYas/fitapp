"""Use cases for the user's training schedule: the weekdays, times and gym they train at.

The schedule is set once (KAN-6 will add the screen for it); the home screen reads it to show
when and where the next workout is (KAN-38). Until that screen exists, every new account starts
with the starter schedule below (DECISIONS.md, entry 9).
"""

from dataclasses import dataclass
from datetime import date, time, timedelta

from sqlalchemy.orm import Session

from app.models import TrainingDay, User
from app.repositories import TrainingDayRepository


@dataclass(frozen=True)
class PlannedDay:
    """One training weekday as given by a caller: 1 = Monday, 7 = Sunday."""

    weekday: int
    start_time: time
    gym: str


STARTER_GYM = 'Campus Gym'
STARTER_START_TIME = time(18, 0)
# Training days as days after `today`: today, two days later, four days later.
STARTER_DAY_OFFSETS = (0, 2, 4)


def starter_training_days(today: date) -> list[PlannedDay]:
    """Three training days a week at the campus gym, the first of them on `today`.

    Temporary stand-in for the setup screen (KAN-6), so a new account has a workout to open today.
    """
    return [
        PlannedDay(
            weekday=(today + timedelta(days=offset)).isoweekday(),
            start_time=STARTER_START_TIME,
            gym=STARTER_GYM,
        )
        for offset in STARTER_DAY_OFFSETS
    ]


class ScheduleService:
    """Schedule use cases over one database session."""

    def __init__(self, db: Session) -> None:
        self._db = db
        self._training_days = TrainingDayRepository(db)

    def training_days(self, user: User) -> list[TrainingDay]:
        """Return the user's training days, Monday first; empty when no schedule is set."""
        return self._training_days.list_for_user(user.id)

    def set_training_days(self, user: User, days: list[PlannedDay]) -> None:
        """Replace the user's schedule with these days."""
        self._training_days.replace_for_user(
            user.id,
            [
                TrainingDay(
                    user_id=user.id, weekday=day.weekday, start_time=day.start_time, gym=day.gym
                )
                for day in days
            ],
        )
        self._db.commit()
