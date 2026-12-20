"""Database tables. Every change here needs a matching Alembic migration."""

from datetime import datetime, time
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

EMAIL_MAX_LENGTH = 320
USERS_EMAIL_UNIQUE = 'uq_users_email'
LOGGED_SETS_CLIENT_ID_UNIQUE = 'uq_logged_sets_user_id_client_id'

# Weights in kg with two decimals, up to 9999.99: room for any machine, exact for 1.25 kg plates.
WEIGHT_KG = Numeric(6, 2)


class Base(DeclarativeBase):
    """Base class of all tables."""


class User(Base):
    """A registered account. `email` is stored lower-cased so it is unique ignoring case."""

    __tablename__ = 'users'
    __table_args__ = (UniqueConstraint('email', name=USERS_EMAIL_UNIQUE),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    email: Mapped[str] = mapped_column(String(EMAIL_MAX_LENGTH))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class LoginSession(Base):
    """A logged-in browser. Only a hash of the cookie token is stored, never the token."""

    __tablename__ = 'sessions'
    __table_args__ = (UniqueConstraint('token_hash', name='uq_sessions_token_hash'),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    token_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class WorkoutStatus(StrEnum):
    """Where a workout stands. A planned workout is the user's next one until it is finished."""

    PLANNED = 'planned'
    DONE = 'done'
    MISSED = 'missed'


class SetRating(StrEnum):
    """How a set felt, when the user says so (KAN-39). No rating means it felt as planned.

    Spelled like `Feedback` in the planner (KAN-45), which reads these to adjust the next set.
    """

    TOO_EASY = 'too_easy'
    TOO_HARD = 'too_hard'


class Workout(Base):
    """One training session of a user, prepared before it starts (FR-2.2)."""

    __tablename__ = 'workouts'
    __table_args__ = (
        UniqueConstraint('user_id', 'planned_for', name='uq_workouts_user_id_planned_for'),
        CheckConstraint("status IN ('planned', 'done', 'missed')", name='ck_workouts_status'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    planned_for: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(Text, default=WorkoutStatus.PLANNED)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    planned_exercises: Mapped[list['PlannedExercise']] = relationship(
        back_populates='workout', order_by='PlannedExercise.position'
    )


class PlannedExercise(Base):
    """One exercise of a workout, in order, with its sets, reps, weight and the reason for it.

    `exercise_id` is an id from the exercise catalogue file; there is no `exercises` table yet
    (docs/er-diagram.md, open point 1), so the application checks it instead of a foreign key.
    """

    __tablename__ = 'planned_exercises'
    __table_args__ = (
        UniqueConstraint('workout_id', 'position', name='uq_planned_exercises_workout_id_position'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    workout_id: Mapped[int] = mapped_column(ForeignKey('workouts.id', ondelete='CASCADE'))
    position: Mapped[int] = mapped_column(SmallInteger)
    exercise_id: Mapped[str] = mapped_column(Text)
    replaced_exercise_id: Mapped[str | None] = mapped_column(Text)
    sets: Mapped[int] = mapped_column(SmallInteger)
    target_reps: Mapped[int] = mapped_column(SmallInteger)
    weight_kg: Mapped[Decimal] = mapped_column(WEIGHT_KG)
    explanation: Mapped[str] = mapped_column(Text)

    workout: Mapped[Workout] = relationship(back_populates='planned_exercises')
    logged_sets: Mapped[list['LoggedSet']] = relationship(
        back_populates='planned_exercise', order_by='(LoggedSet.performed_at, LoggedSet.id)'
    )


class LoggedSet(Base):
    """One set the user did, one row per tap.

    `client_id` is made by the browser, so sending the same set twice stores it once (FR-8.5).
    """

    __tablename__ = 'logged_sets'
    __table_args__ = (UniqueConstraint('user_id', 'client_id', name=LOGGED_SETS_CLIENT_ID_UNIQUE),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    client_id: Mapped[UUID]
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    # Null for a set that was not planned. Kept as history if its planned exercise goes away.
    planned_exercise_id: Mapped[int | None] = mapped_column(
        ForeignKey('planned_exercises.id', ondelete='SET NULL'), index=True
    )
    exercise_id: Mapped[str] = mapped_column(Text)
    weight_kg: Mapped[Decimal] = mapped_column(WEIGHT_KG)
    reps: Mapped[int] = mapped_column(SmallInteger)
    # A SetRating value, or null for a set done as planned. The API accepts nothing else.
    rating: Mapped[str | None] = mapped_column(Text)
    performed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    planned_exercise: Mapped[PlannedExercise | None] = relationship(back_populates='logged_sets')


class TrainingDay(Base):
    """One weekday the user trains on: when and where, their implementation intention (KAN-38).

    `start_time` is wall-clock time where the user lives; the browser compares it with its own
    clock, so the server needs no time zone for it.
    """

    __tablename__ = 'training_days'
    __table_args__ = (CheckConstraint('weekday BETWEEN 1 AND 7', name='ck_training_days_weekday'),)

    user_id: Mapped[int] = mapped_column(
        ForeignKey('users.id', ondelete='CASCADE'), primary_key=True
    )
    weekday: Mapped[int] = mapped_column(SmallInteger, primary_key=True)  # 1 = Monday
    start_time: Mapped[time] = mapped_column(Time)
    gym: Mapped[str] = mapped_column(Text)
