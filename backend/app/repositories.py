"""Data access. All SQL of the application lives here."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, selectinload

from app.models import (
    LoggedSet,
    LoginSession,
    PlannedExercise,
    TrainingDay,
    User,
    Workout,
    WorkoutStatus,
)


class UserRepository:
    """Reads and writes `users` rows. Callers commit."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, user: User) -> None:
        """Stage a new user; the unique e-mail is checked when the caller commits."""
        self._db.add(user)

    def find_by_email(self, email: str) -> User | None:
        """Return the user with this (already normalised) e-mail, or None."""
        return self._db.scalar(select(User).where(User.email == email))

    def delete_by_email(self, email: str) -> None:
        """Delete the user with this (already normalised) e-mail and everything they own."""
        self._db.execute(delete(User).where(User.email == email))


class SessionRepository:
    """Reads and writes `sessions` rows. Callers commit."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, login_session: LoginSession) -> None:
        """Stage a new session row."""
        self._db.add(login_session)

    def find_user_by_token_hash(self, token_hash: str, *, now: datetime) -> User | None:
        """Return the owner of an unexpired session with this token hash, or None."""
        query = (
            select(User)
            .join(LoginSession, LoginSession.user_id == User.id)
            .where(LoginSession.token_hash == token_hash, LoginSession.expires_at > now)
        )
        return self._db.scalar(query)

    def delete_expired(self, *, now: datetime) -> None:
        """Delete every session that expired before `now`."""
        self._db.execute(delete(LoginSession).where(LoginSession.expires_at <= now))

    def delete_by_token_hash(self, token_hash: str) -> None:
        """Delete the session with this token hash, if there is one."""
        self._db.execute(delete(LoginSession).where(LoginSession.token_hash == token_hash))


class WorkoutRepository:
    """Reads and writes `workouts`, `planned_exercises` and `logged_sets`. Callers commit.

    Every query takes the owner's user id, so no caller can reach another user's rows.
    """

    def __init__(self, db: Session) -> None:
        self._db = db

    def add(self, workout: Workout) -> None:
        """Stage a new workout together with its planned exercises."""
        self._db.add(workout)

    def lock_owner(self, user_id: int) -> None:
        """Lock the user's row until the transaction ends, so their workouts change one at a time."""
        self._db.execute(select(User.id).where(User.id == user_id).with_for_update())

    def add_logged_set(self, logged_set: LoggedSet) -> None:
        """Stage a new logged set; the unique client id is checked when the caller commits."""
        self._db.add(logged_set)

    def find_next(self, user_id: int) -> Workout | None:
        """Return the user's earliest planned workout, with its exercises and their sets."""
        query = (
            select(Workout)
            .where(Workout.user_id == user_id, Workout.status == WorkoutStatus.PLANNED)
            .order_by(Workout.planned_for)
            .limit(1)
            .options(
                selectinload(Workout.planned_exercises).selectinload(PlannedExercise.logged_sets)
            )
        )
        return self._db.scalar(query)

    def finished(self, user_id: int, *, limit: int) -> list[Workout]:
        """Return the user's `limit` latest done workouts, newest first, with exercises and sets."""
        query = (
            select(Workout)
            .where(Workout.user_id == user_id, Workout.status == WorkoutStatus.DONE)
            .order_by(Workout.finished_at.desc(), Workout.id.desc())
            .limit(limit)
            .options(
                selectinload(Workout.planned_exercises).selectinload(PlannedExercise.logged_sets)
            )
        )
        return list(self._db.scalars(query))

    def logged_sets(self, user_id: int) -> list[LoggedSet]:
        """Return every set the user has logged, oldest first."""
        query = (
            select(LoggedSet)
            .where(LoggedSet.user_id == user_id)
            .order_by(LoggedSet.performed_at, LoggedSet.id)
        )
        return list(self._db.scalars(query))

    def find_logged_set(self, user_id: int, client_id: UUID) -> LoggedSet | None:
        """Return the user's set with this browser-made id, or None."""
        query = select(LoggedSet).where(
            LoggedSet.user_id == user_id, LoggedSet.client_id == client_id
        )
        return self._db.scalar(query)


class TrainingDayRepository:
    """Reads and writes `training_days`, always for one user. Callers commit."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def list_for_user(self, user_id: int) -> list[TrainingDay]:
        """Return the user's training days, Monday first."""
        query = (
            select(TrainingDay).where(TrainingDay.user_id == user_id).order_by(TrainingDay.weekday)
        )
        return list(self._db.scalars(query))

    def replace_for_user(self, user_id: int, days: list[TrainingDay]) -> None:
        """Stage the user's training days in place of the ones stored."""
        self._db.execute(delete(TrainingDay).where(TrainingDay.user_id == user_id))
        self._db.add_all(days)
