"""Create the demo accounts for the end-of-semester demo.

Run from backend/ (or inside the backend container): `python -m app.seed`.

- `demo.new@example.com`: a fresh account with nothing logged yet.
- `demo.returning@example.com`: an account with six weeks of made-up training already logged,
  three workouts a week, so the next workout, the body map and the progress charts have a
  history to build on. Every third workout misses two reps on each exercise's last set, so the
  weights hold that time and the history looks like real training.

Both get the starter schedule every new account gets (three days a week at 18:00, starting on
the day the script runs), so the home screen offers today's workout during the demo. "Today" is
the day in UTC.

Both use the password in DEMO_ACCOUNT_PASSWORD. Running the script again deletes both accounts
and everything they own, then creates them afresh, so every demo starts from the same state.
No other account is touched.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy.orm import Session

from app.accounts import AccountService, normalize_email
from app.config import Settings, get_settings
from app.db import get_session_factory
from app.models import User
from app.repositories import UserRepository
from app.schedule import ScheduleService, starter_training_days
from app.schemas import PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH
from app.workouts import WorkoutService

NEW_USER_EMAIL = 'demo.new@example.com'
RETURNING_USER_EMAIL = 'demo.returning@example.com'
DEMO_EMAILS = (NEW_USER_EMAIL, RETURNING_USER_EMAIL)
HISTORY_WEEKS = 6
# Days before the seed runs that a week's three workouts were done, for the most recent week.
WORKOUT_DAYS_AGO = (1, 3, 5)
WORKOUT_START_HOUR_UTC = 15  # 18:00 in Istanbul
# Every SHORT_WORKOUT_EVERY-th workout (the second, fifth, ...) misses MISSED_REPS on last sets.
SHORT_WORKOUT_EVERY = 3
MISSED_REPS = 2
# Time between two logged sets of a seeded workout, so their order is the order done.
SET_INTERVAL = timedelta(minutes=2)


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
        schedule.set_training_days(user, starter_training_days(now.date()))
    workouts = WorkoutService(db)
    for index, started_at in enumerate(history_start_times(now)):
        short = index % SHORT_WORKOUT_EVERY == 1
        _log_workout(workouts, returning_user, started_at=started_at, short=short)


def history_start_times(now: datetime) -> list[datetime]:
    """When each made-up workout of the returning account started, oldest first."""
    days_ago = sorted(
        (days + 7 * week for week in range(HISTORY_WEEKS) for days in WORKOUT_DAYS_AGO),
        reverse=True,
    )
    return [
        (now - timedelta(days=days)).replace(
            hour=WORKOUT_START_HOUR_UTC, minute=0, second=0, microsecond=0
        )
        for days in days_ago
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


def _log_workout(
    workouts: WorkoutService, user: User, *, started_at: datetime, short: bool
) -> None:
    """Plan a workout at `started_at`, do every planned set, and finish it.

    Every set is done as planned, except that a `short` workout misses MISSED_REPS on the last
    set of each exercise.
    """
    workout, _ = workouts.prepare_next(user, now=started_at)
    performed_at = started_at
    for planned in workout.planned_exercises:
        for number in range(1, planned.sets + 1):
            performed_at += SET_INTERVAL
            missed = MISSED_REPS if short and number == planned.sets else 0
            workouts.record_set(
                user,
                client_id=uuid4(),
                planned_exercise_id=planned.id,
                weight_kg=planned.weight_kg,
                reps=planned.target_reps - missed,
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
