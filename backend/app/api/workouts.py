"""Today's workout and one-tap set logging."""
import dataclasses
import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import set_logs
from app.api.deps import get_session
from app.planner import catalogue, workout

router = APIRouter()

DbSession = Annotated[Session, Depends(get_session)]

MAX_WEIGHT_KG = 500
MAX_REPS = 100


class SetIn(BaseModel):
    """A completed set as the client sends it."""

    exercise_id: str
    weight_kg: float = Field(ge=0, le=MAX_WEIGHT_KG)
    reps: int = Field(ge=1, le=MAX_REPS)


@router.get('/api/workouts/today')
def today(session: DbSession) -> list[dict]:
    """The planned workout for today, built from the log."""
    plan = workout.build(catalogue.load(), set_logs.last_sessions(session))
    return [dataclasses.asdict(planned) for planned in plan]


@router.post('/api/sets', status_code=status.HTTP_201_CREATED)
def log_set(completed: SetIn, session: DbSession) -> None:
    """Record one completed set; an exercise outside the catalogue is refused."""
    if completed.exercise_id not in catalogue.load():
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT,
                            f'unknown exercise {completed.exercise_id!r}')
    set_logs.add(session, exercise_id=completed.exercise_id, weight_kg=completed.weight_kg,
                 reps=completed.reps, logged_at=datetime.datetime.now(datetime.UTC))
