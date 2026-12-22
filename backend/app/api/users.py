"""Routes for the logged-in user's own account.

There is deliberately no route taking a user id: every route acts on the session's own user,
so one user has no way to address another user's data.
"""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status

from app.accounts import EmailAlreadyRegistered
from app.api.dependencies import (
    AccountServiceDep,
    CurrentUserDep,
    ScheduleServiceDep,
    WorkoutServiceDep,
)
from app.schemas import (
    CharacterResponse,
    ErrorResponse,
    ExerciseStrengthResponse,
    LevelResponse,
    MuscleStatsResponse,
    MuscleStatusResponse,
    TrainingDayResponse,
    UpdateMeRequest,
    UserResponse,
)

router = APIRouter(
    prefix='/users',
    tags=['users'],
    responses={status.HTTP_401_UNAUTHORIZED: {'model': ErrorResponse}},
)


@router.get('/me')
def read_me(user: CurrentUserDep) -> UserResponse:
    """Return the logged-in user's account."""
    return UserResponse.model_validate(user)


@router.patch('/me', responses={status.HTTP_409_CONFLICT: {'model': ErrorResponse}})
def update_me(
    body: UpdateMeRequest, user: CurrentUserDep, accounts: AccountServiceDep
) -> UserResponse:
    """Change the logged-in user's e-mail address."""
    try:
        accounts.change_email(user, body.email)
    except EmailAlreadyRegistered as error:
        raise HTTPException(status.HTTP_409_CONFLICT, 'E-mail already registered.') from error
    return UserResponse.model_validate(user)


@router.get('/me/training-days')
def read_my_training_days(
    user: CurrentUserDep, schedule: ScheduleServiceDep
) -> list[TrainingDayResponse]:
    """Return the weekdays the user trains on, Monday first; empty when no schedule is set."""
    return [TrainingDayResponse.model_validate(day) for day in schedule.training_days(user)]


@router.get('/me/muscles')
def read_my_muscles(
    user: CurrentUserDep, workouts: WorkoutServiceDep
) -> list[MuscleStatusResponse]:
    """Return weekly sets and recovery for each of the 13 muscle groups, from the user's log."""
    statuses = workouts.muscle_statuses(user, now=datetime.now(UTC))
    return [MuscleStatusResponse.model_validate(status_) for status_ in statuses]


@router.get('/me/character')
def read_my_character(user: CurrentUserDep, workouts: WorkoutServiceDep) -> CharacterResponse:
    """Return the character's XP and level, a level per muscle group, strength and fatigue."""
    stats = workouts.character(user, now=datetime.now(UTC))
    return CharacterResponse(
        xp=stats.xp,
        level=LevelResponse.model_validate(stats.level),
        muscles=[MuscleStatsResponse.model_validate(muscle) for muscle in stats.muscles],
        strength=[
            ExerciseStrengthResponse(
                exercise_id=item.exercise_id,
                exercise_name=workouts.exercise_name(item.exercise_id),
                one_rep_max_kg=item.one_rep_max_kg,
            )
            for item in stats.strength
        ],
    )
