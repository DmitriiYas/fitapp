"""Create the demo accounts for the end-of-semester demo.

Run from backend/ (or inside the backend container): `python -m app.seed`.

- `demo.new@example.com`: a fresh account with nothing logged yet.
- `demo.returning@example.com`: an account whose workout of a week ago is already logged in
  full, so the next workout can build on it.

Both train three days a week at 18:00 at the demo gym, starting on the day the script runs, so
the home screen offers today's workout during the demo. "Today" is the day in UTC.

Both use the password in DEMO_ACCOUNT_PASSWORD. Running the script again deletes both accounts
and everything they own, then creates them afresh, so every demo starts from the same state.
No other account is touched.
"""

from datetime import UTC, datetime, time, timedelta
from uuid import uuid4

from sqlalchemy.orm import Session

from app.accounts import AccountService, normalize_email
from app.config import Settings, get_settings
from app.db import get_session_factory
from app.models import User
from app.repositories import UserRepository
from app.schedule import PlannedDay, ScheduleService
from app.schemas import PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH
from app.workouts import WorkoutService

NEW_USER_EMAIL = 'demo.new@example.com'
RETURNING_USER_EMAIL = 'demo.returning@example.com'
DEMO_EMAILS = (NEW_USER_EMAIL, RETURNING_USER_EMAIL)
LAST_WORKOUT_AGE = timedelta(days=7)
# Time between two logged sets of the seeded workout, so their order is the order done.
SET_INTERVAL = timedelta(minutes=2)
DEMO_GYM = 'Campus Gym'
DEMO_START_TIME = time(18, 0)
# Training days as days after the day the script runs: today, two days later, four days later.
DEMO_TRAINING_DAY_OFFSETS = (0, 2, 4)


class SeedError(Exception):
    """The seed cannot run with the current settings; the message says what to fix."""


def seed(db: Session, settings: Settings, *, now: datetime) -> None:
    """Delete and recreate both demo accounts."""
    password = _demo_password(settings)
    users = UserRepository(db)
    for email in DEMO_EMAILS:
        users.delete_by_email(normalize_email(email))
    db.commit()

    accounts = AccountService(db, settings)
    new_user = accounts.register(email=NEW_USER_EMAIL, password=password)
    returning_user = accounts.register(email=RETURNING_USER_EMAIL, password=password)
    schedule = ScheduleService(db)
    for user in (new_user, returning_user):
        schedule.set_training_days(user, demo_training_days(now))
    _log_full_workout(WorkoutService(db), returning_user, started_at=now - LAST_WORKOUT_AGE)


def demo_training_days(now: datetime) -> list[PlannedDay]:
    """Three training days a week, the first of them on the day of `now`."""
    return [
        PlannedDay(
            weekday=(now + timedelta(days=offset)).isoweekday(),
            start_time=DEMO_START_TIME,
            gym=DEMO_GYM,
        )
        for offset in DEMO_TRAINING_DAY_OFFSETS
    ]


def _demo_password(settings: Settings) -> str:
    if settings.demo_account_password is None:
        raise SeedError('DEMO_ACCOUNT_PASSWORD is not set. Add it to backend/.env.')
    password = settings.demo_account_password.get_secret_value()
    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        raise SeedError(
            f'DEMO_ACCOUNT_PASSWORD must be {PASSWORD_MIN_LENGTH} to {PASSWORD_MAX_LENGTH} '
            'characters, like any password.'
        )
    return password


def _log_full_workout(workouts: WorkoutService, user: User, *, started_at: datetime) -> None:
    """Plan a workout at `started_at`, do every planned set as planned, and finish it."""
    workout, _ = workouts.prepare_next(user, now=started_at)
    performed_at = started_at
    for planned in workout.planned_exercises:
        for _ in range(planned.sets):
            performed_at += SET_INTERVAL
            workouts.record_set(
                user,
                client_id=uuid4(),
                planned_exercise_id=planned.id,
                weight_kg=planned.weight_kg,
                reps=planned.target_reps,
                now=performed_at,
            )
    workouts.finish_next(user, now=performed_at + SET_INTERVAL)


def main() -> None:
    """Seed the database named by the settings and say which accounts exist now."""
    settings = get_settings()
    with get_session_factory()() as db:
        seed(db, settings, now=datetime.now(UTC))
    print(f'Demo accounts ready: {", ".join(DEMO_EMAILS)} (password: DEMO_ACCOUNT_PASSWORD).')


if __name__ == '__main__':
    try:
        main()
    except SeedError as error:
        raise SystemExit(f'Seed failed: {error}') from error
