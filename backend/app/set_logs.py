"""Repository for logged sets: the only module that queries the `set_logs` table."""
import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import SetLog
from app.planner.progression import LoggedSet


def add(session: Session, *, exercise_id: str, weight_kg: float, reps: int,
        logged_at: datetime.datetime) -> None:
    """Record one completed set."""
    session.add(SetLog(exercise_id=exercise_id, weight_kg=weight_kg, reps=reps,
                       logged_at=logged_at))


def last_sessions(session: Session) -> dict[str, list[LoggedSet]]:
    """Per exercise, the sets logged on the most recent day that exercise was trained."""
    last_day = (select(SetLog.exercise_id, func.max(func.date(SetLog.logged_at)).label('day'))
                .group_by(SetLog.exercise_id).subquery())
    rows = session.execute(
        select(SetLog.exercise_id, SetLog.weight_kg, SetLog.reps)
        .join(last_day, (SetLog.exercise_id == last_day.c.exercise_id)
              & (func.date(SetLog.logged_at) == last_day.c.day))
        .order_by(SetLog.id))
    sessions: dict[str, list[LoggedSet]] = {}
    for exercise_id, weight_kg, reps in rows:
        sessions.setdefault(exercise_id, []).append(LoggedSet(weight_kg=weight_kg, reps=reps))
    return sessions
