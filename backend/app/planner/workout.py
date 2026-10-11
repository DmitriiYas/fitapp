"""Today's workout: the exercises, sets, reps and weights the user does without choosing anything."""
import dataclasses

from app.planner import progression
from app.planner.catalogue import Exercise
from app.planner.progression import LoggedSet

# Until the volume and recovery rules exist, every workout is the same full-body session.
STARTER_EXERCISE_IDS = ('leg-press', 'chest-press', 'lat-pulldown')


@dataclasses.dataclass(frozen=True)
class PlannedExercise:
    """One exercise of a planned workout."""

    exercise_id: str
    name: str
    sets: int
    reps: int
    weight_kg: float


def build(catalogue: dict[str, Exercise],
          last_sessions: dict[str, list[LoggedSet]]) -> list[PlannedExercise]:
    """Plan today's workout from each exercise's last logged session; same input, same plan."""
    planned = []
    for exercise_id in STARTER_EXERCISE_IDS:
        exercise = catalogue[exercise_id]
        planned.append(PlannedExercise(
            exercise_id=exercise.id,
            name=exercise.name,
            sets=progression.SETS_PER_EXERCISE,
            reps=progression.TARGET_REPS,
            weight_kg=progression.next_weight(exercise, last_sessions.get(exercise.id, [])),
        ))
    return planned
