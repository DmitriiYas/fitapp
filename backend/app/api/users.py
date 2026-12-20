"""Routes for the logged-in user's own account.

There is deliberately no route taking a user id: every route acts on the session's own user,
so one user has no way to address another user's data.
"""

from fastapi import APIRouter, HTTPException, status

from app.accounts import EmailAlreadyRegistered
from app.api.dependencies import AccountServiceDep, CurrentUserDep, ScheduleServiceDep
from app.schemas import ErrorResponse, TrainingDayResponse, UpdateMeRequest, UserResponse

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
