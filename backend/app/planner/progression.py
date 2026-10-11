"""Progression rule: the working weight for an exercise's next session, from its last session.

Keep the weight until every planned set reaches the target reps, then add one weight step.
Conservative on purpose, because the user never checks the weight.
"""
import dataclasses

from app.planner.catalogue import Exercise

SETS_PER_EXERCISE = 3
TARGET_REPS = 12


@dataclasses.dataclass(frozen=True)
class LoggedSet:
    """One completed set from the user's log."""

    weight_kg: float
    reps: int


def next_weight(exercise: Exercise, last_session: list[LoggedSet]) -> float:
    """Working weight for the next session; the starting weight when there is no history."""
    if not last_session:
        return exercise.start_weight_kg
    working_weight = max(logged.weight_kg for logged in last_session)
    if _earned_increase(last_session, working_weight):
        return working_weight + exercise.weight_step_kg
    return working_weight


def _earned_increase(last_session: list[LoggedSet], working_weight: float) -> bool:
    """Whether every planned set was done at the working weight and reached the target reps."""
    full_sets = [logged for logged in last_session
                 if logged.weight_kg == working_weight and logged.reps >= TARGET_REPS]
    return len(full_sets) >= SETS_PER_EXERCISE
