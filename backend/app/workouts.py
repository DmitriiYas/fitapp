"""Use cases for workouts: prepare the next workout, record a done set, finish the workout.

Plain application logic: it raises the errors below and leaves HTTP to the API layer. Every use
case takes the logged-in user and touches only that user's rows.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    LOGGED_SETS_CLIENT_ID_UNIQUE,
    LoggedSet,
    PlannedExercise,
    SetRating,
    User,
    Workout,
    WorkoutStatus,
)
from app.planner import catalogue
from app.planner.catalogue import Exercise
from app.repositories import WorkoutRepository

# Until the planner of KAN-13 is merged, every workout is this fixed full-body session at the
# catalogue start weights. The fields of PlanItem match the planner's PlannedExercise, so
# switching to `app.planner.workout.plan_workout` only changes `_plan`.
FIXED_WORKOUT_EXERCISES = ('leg-press', 'chest-press', 'lat-pulldown')
FIXED_WORKOUT_SETS = 3
FIXED_WORKOUT_REPS = 12


class NoNextWorkout(Exception):
    """The user has no planned workout."""


class PlannedExerciseNotFound(Exception):
    """The planned exercise is not part of the user's next workout."""


@dataclass(frozen=True)
class PlanItem:
    """One exercise the next workout should contain."""

    exercise_id: str
    sets: int
    reps: int
    weight_kg: float
    explanation: str


@dataclass(frozen=True)
class WorkoutSummary:
    """What a finished workout contained: every set done, and the total weight moved."""

    workout: Workout
    sets: list[LoggedSet]

    @property
    def total_kg(self) -> Decimal:
        """Weight times reps, summed over all sets."""
        return sum((logged_set.weight_kg * logged_set.reps for logged_set in self.sets), Decimal(0))


class WorkoutService:
    """Workout use cases over one database session. Each command commits its own work."""

    def __init__(self, db: Session, exercises: dict[str, Exercise] | None = None) -> None:
        self._db = db
        self._workouts = WorkoutRepository(db)
        self._exercises = exercises if exercises is not None else catalogue.load()

    def exercise_name(self, exercise_id: str) -> str:
        """Return the catalogue name of an exercise."""
        return self._exercises[exercise_id].name

    def weight_step_kg(self, exercise_id: str) -> float:
        """Return how much the weight of an exercise goes up or down in one step."""
        return self._exercises[exercise_id].weight_step_kg

    def find_next(self, user: User) -> Workout | None:
        """Return the user's next planned workout, or None when nothing is planned."""
        return self._workouts.find_next(user.id)

    def prepare_next(self, user: User, *, now: datetime) -> tuple[Workout, bool]:
        """Plan a workout for `now` unless one is planned; return the next workout either way.

        The second value says whether it was planned now. Two requests at once (a double tap,
        or React running an effect twice) plan one workout: the second waits for the first.
        """
        self._workouts.lock_owner(user.id)
        planned = self._workouts.find_next(user.id)
        if planned is not None:
            # Nothing changed; committing ends the transaction and releases the lock. Unlike a
            # rollback it keeps the loaded rows, as the session does not expire them on commit.
            self._db.commit()
            return planned, False
        workout = Workout(user_id=user.id, planned_for=now, status=WorkoutStatus.PLANNED)
        workout.planned_exercises = [
            _planned_exercise(position, item) for position, item in enumerate(self._plan(), start=1)
        ]
        self._workouts.add(workout)
        self._db.commit()
        return workout, True

    def record_set(
        self,
        user: User,
        *,
        client_id: UUID,
        planned_exercise_id: int,
        weight_kg: Decimal,
        reps: int,
        rating: SetRating | None = None,
        now: datetime,
    ) -> LoggedSet:
        """Store one done set of the next workout, with how it felt if the user said, and return it.

        A set whose `client_id` is already stored is returned unchanged, so a resent request
        (a double tap, a retry after a lost connection) never stores the set twice.
        """
        stored = self._workouts.find_logged_set(user.id, client_id)
        if stored is not None:
            return stored
        workout = self._require_next(user)
        planned = _find_planned_exercise(workout.planned_exercises, planned_exercise_id)
        if workout.started_at is None:
            workout.started_at = now
        logged_set = LoggedSet(
            client_id=client_id,
            user_id=user.id,
            # Through the relationship, so the planned exercise's list of sets includes it now.
            planned_exercise=planned,
            exercise_id=planned.exercise_id,
            weight_kg=weight_kg,
            reps=reps,
            rating=rating,
            performed_at=now,
        )
        self._workouts.add_logged_set(logged_set)
        return self._commit_set(user, logged_set)

    def finish_next(self, user: User, *, now: datetime) -> WorkoutSummary:
        """Mark the next workout done and return what was done in it."""
        workout = self._require_next(user)
        workout.status = WorkoutStatus.DONE
        workout.finished_at = now
        self._db.commit()
        sets = [
            logged_set
            for planned in workout.planned_exercises
            for logged_set in planned.logged_sets
        ]
        return WorkoutSummary(workout=workout, sets=sets)

    def _plan(self) -> list[PlanItem]:
        """The exercises of the next workout (fixed until the KAN-13 planner is merged)."""
        return [
            PlanItem(
                exercise_id=exercise_id,
                sets=FIXED_WORKOUT_SETS,
                reps=FIXED_WORKOUT_REPS,
                weight_kg=self._exercises[exercise_id].start_weight_kg,
                explanation=(
                    f'{self._exercises[exercise_id].start_weight_kg:g} kg: '
                    'first time, so it starts light.'
                ),
            )
            for exercise_id in FIXED_WORKOUT_EXERCISES
        ]

    def _require_next(self, user: User) -> Workout:
        workout = self._workouts.find_next(user.id)
        if workout is None:
            raise NoNextWorkout
        return workout

    def _commit_set(self, user: User, logged_set: LoggedSet) -> LoggedSet:
        """Commit a new set. If the same set was stored meanwhile, return that one instead.

        Relying on the unique constraint (not only the lookup first) covers two requests racing.
        """
        try:
            self._db.commit()
        except IntegrityError as error:
            self._db.rollback()
            if _violated_constraint(error) != LOGGED_SETS_CLIENT_ID_UNIQUE:
                raise
            stored = self._workouts.find_logged_set(user.id, logged_set.client_id)
            if stored is None:
                raise
            return stored
        return logged_set


def _planned_exercise(position: int, item: PlanItem) -> PlannedExercise:
    return PlannedExercise(
        position=position,
        exercise_id=item.exercise_id,
        sets=item.sets,
        target_reps=item.reps,
        weight_kg=Decimal(str(item.weight_kg)),
        explanation=item.explanation,
    )


def _find_planned_exercise(
    planned_exercises: Sequence[PlannedExercise], planned_exercise_id: int
) -> PlannedExercise:
    for planned in planned_exercises:
        if planned.id == planned_exercise_id:
            return planned
    raise PlannedExerciseNotFound


def _violated_constraint(error: IntegrityError) -> str | None:
    """Return the name of the constraint PostgreSQL reported, if the driver gives one."""
    diagnostics = getattr(error.orig, 'diag', None)
    return getattr(diagnostics, 'constraint_name', None)
