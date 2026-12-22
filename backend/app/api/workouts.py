"""Routes for the logged-in user's workouts: the next one (see it, prepare it, log its sets,
finish it) and the finished ones.

Like every route, these act on the session's own user and take no user id or workout id: the
"next" workout is always the logged-in user's earliest planned one.
"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.api.dependencies import CurrentUserDep, WorkoutServiceDep
from app.models import LoggedSet, PlannedExercise, Workout
from app.schemas import (
    DoneSetResponse,
    ErrorResponse,
    LoggedSetResponse,
    PlannedExerciseResponse,
    RecordSetRequest,
    WorkoutResponse,
    WorkoutSummaryResponse,
)
from app.workouts import NoNextWorkout, PlannedExerciseNotFound, WorkoutService, WorkoutSummary

router = APIRouter(
    prefix='/workouts',
    tags=['workouts'],
    responses={status.HTTP_401_UNAUTHORIZED: {'model': ErrorResponse}},
)

NO_NEXT_WORKOUT = 'No workout is planned.'
HISTORY_DEFAULT_LIMIT = 50
HISTORY_MAX_LIMIT = 200
NO_NEXT_WORKOUT_RESPONSE = {
    status.HTTP_404_NOT_FOUND: {'model': ErrorResponse, 'description': NO_NEXT_WORKOUT}
}


@router.get('/history')
def read_history(
    user: CurrentUserDep,
    workouts: WorkoutServiceDep,
    limit: Annotated[int, Query(ge=1, le=HISTORY_MAX_LIMIT)] = HISTORY_DEFAULT_LIMIT,
) -> list[WorkoutResponse]:
    """Return the latest finished workouts, newest first, with every exercise and set done."""
    return [_workout_response(workout, workouts) for workout in workouts.history(user, limit=limit)]


@router.get('/next', responses=NO_NEXT_WORKOUT_RESPONSE)
def read_next_workout(user: CurrentUserDep, workouts: WorkoutServiceDep) -> WorkoutResponse:
    """Return the next workout with its exercises and the sets already done."""
    workout = workouts.find_next(user)
    if workout is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, NO_NEXT_WORKOUT)
    return _workout_response(workout, workouts)


@router.post(
    '/next',
    status_code=status.HTTP_201_CREATED,
    responses={status.HTTP_200_OK: {'description': 'A workout was already planned'}},
)
def prepare_next_workout(
    response: Response, user: CurrentUserDep, workouts: WorkoutServiceDep
) -> WorkoutResponse:
    """Plan the next workout if none is planned, and return the next workout either way."""
    workout, planned_now = workouts.prepare_next(user, now=datetime.now(UTC))
    if not planned_now:
        response.status_code = status.HTTP_200_OK
    return _workout_response(workout, workouts)


@router.post(
    '/next/sets',
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_404_NOT_FOUND: {
            'model': ErrorResponse,
            'description': 'No workout is planned, or the exercise is not part of it',
        }
    },
)
def record_set(
    body: RecordSetRequest, user: CurrentUserDep, workouts: WorkoutServiceDep
) -> LoggedSetResponse:
    """Store one done set, with an optional rating. Resending a `client_id` returns the stored set."""
    try:
        logged_set = workouts.record_set(
            user,
            client_id=body.client_id,
            planned_exercise_id=body.planned_exercise_id,
            weight_kg=body.weight_kg,
            reps=body.reps,
            rating=body.rating,
            now=datetime.now(UTC),
        )
    except NoNextWorkout as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, NO_NEXT_WORKOUT) from error
    except PlannedExerciseNotFound as error:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, 'This exercise is not part of your next workout.'
        ) from error
    return _logged_set_response(logged_set)


@router.post('/next/finish', responses=NO_NEXT_WORKOUT_RESPONSE)
def finish_next_workout(
    user: CurrentUserDep, workouts: WorkoutServiceDep
) -> WorkoutSummaryResponse:
    """Mark the next workout done and return what was done: every set and the kg lifted."""
    try:
        summary = workouts.finish_next(user, now=datetime.now(UTC))
    except NoNextWorkout as error:
        raise HTTPException(status.HTTP_404_NOT_FOUND, NO_NEXT_WORKOUT) from error
    return _summary_response(summary, workouts)


def _workout_response(workout: Workout, workouts: WorkoutService) -> WorkoutResponse:
    return WorkoutResponse(
        id=workout.id,
        planned_for=workout.planned_for,
        status=workout.status,
        started_at=workout.started_at,
        finished_at=workout.finished_at,
        exercises=[_planned_response(planned, workouts) for planned in workout.planned_exercises],
    )


def _planned_response(
    planned: PlannedExercise, workouts: WorkoutService
) -> PlannedExerciseResponse:
    return PlannedExerciseResponse(
        id=planned.id,
        position=planned.position,
        exercise_id=planned.exercise_id,
        exercise_name=workouts.exercise_name(planned.exercise_id),
        sets=planned.sets,
        target_reps=planned.target_reps,
        weight_kg=float(planned.weight_kg),
        weight_step_kg=workouts.weight_step_kg(planned.exercise_id),
        explanation=planned.explanation,
        logged_sets=[_logged_set_response(logged_set) for logged_set in planned.logged_sets],
    )


def _logged_set_response(logged_set: LoggedSet) -> LoggedSetResponse:
    return LoggedSetResponse.model_validate(logged_set)


def _summary_response(summary: WorkoutSummary, workouts: WorkoutService) -> WorkoutSummaryResponse:
    workout = summary.workout
    return WorkoutSummaryResponse(
        workout_id=workout.id,
        started_at=workout.started_at,
        finished_at=workout.finished_at,
        sets=[
            DoneSetResponse(
                exercise_id=logged_set.exercise_id,
                exercise_name=workouts.exercise_name(logged_set.exercise_id),
                weight_kg=float(logged_set.weight_kg),
                reps=logged_set.reps,
            )
            for logged_set in summary.sets
        ],
        set_count=len(summary.sets),
        total_kg=float(summary.total_kg),
    )
