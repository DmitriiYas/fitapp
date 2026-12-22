"""Character stats from the training log (revised proposal, F2): XP and level, a level per muscle
group, estimated strength per exercise, and fatigue per muscle group.

- XP: 1 XP per `KG_PER_XP` kg moved (weight times reps), the rate the workout summary already
  shows (DECISIONS.md #9).
- Character level: level n starts at `XP_PER_LEVEL_STEP` × (n - 1)² XP, so each level takes a
  little longer than the one before.
- Muscle-group level: the same curve over all sets ever done for the group, counted like weekly
  volume (1 per primary muscle, `volume.SECONDARY_SET_SHARE` per secondary): level n starts at
  `SETS_PER_LEVEL_STEP` × (n - 1)² sets.
- Strength per exercise: the best estimated one-rep max of its sets, by Epley's formula
  weight × (1 + reps / 30).
- Fatigue per muscle group: 100 minus its recovery percent (KAN-44), so 100 right after training
  and 0 once recovered. The planner can read it from here.

Everything is worked out from the log on each read, so the stats change with every logged set.
Pure functions of their inputs.
"""

import math
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from app.planner import volume
from app.planner.catalogue import Exercise, MuscleGroup

KG_PER_XP = 10
XP_PER_LEVEL_STEP = 100
SETS_PER_LEVEL_STEP = 5
EPLEY_REPS_DIVISOR = 30


@dataclass(frozen=True)
class LiftedSet:
    """One logged set, as far as the stats need it."""

    exercise_id: str
    weight_kg: float
    reps: int
    performed_at: datetime


@dataclass(frozen=True)
class Level:
    """A level on the square curve, with where it starts and where the next one starts."""

    level: int
    current: float
    level_start: float
    next_level_start: float


@dataclass(frozen=True)
class MuscleStats:
    group: MuscleGroup
    total_sets: float
    level: Level
    fatigue_percent: int


@dataclass(frozen=True)
class ExerciseStrength:
    exercise_id: str
    one_rep_max_kg: float


@dataclass(frozen=True)
class Character:
    xp: int
    level: Level
    muscles: list[MuscleStats]
    strength: list[ExerciseStrength]


def level_on_curve(amount: float, step: float) -> Level:
    """Level n starts at step × (n - 1)²: 0 → 1, step → 2, 4 × step → 3, 9 × step → 4."""
    level = 1 + math.isqrt(int(max(amount, 0) // step))
    return Level(
        level=level,
        current=amount,
        level_start=step * (level - 1) ** 2,
        next_level_start=step * level**2,
    )


def estimate_one_rep_max(weight_kg: float, reps: int) -> float:
    """Epley's estimate, rounded to 0.1 kg; the weight itself for a single rep, 0 for none."""
    if reps <= 0:
        return 0.0
    if reps == 1:
        return weight_kg
    return round(weight_kg * (1 + reps / EPLEY_REPS_DIVISOR), 1)


def character(
    sets: Iterable[LiftedSet], exercises: dict[str, Exercise], *, now: datetime
) -> Character:
    """All stats at `now`. Sets after `now` and sets of exercises not in the catalogue are ignored."""
    counted = [
        lifted for lifted in sets if lifted.performed_at <= now and lifted.exercise_id in exercises
    ]
    kg_moved = sum(lifted.weight_kg * lifted.reps for lifted in counted)
    xp = int(kg_moved // KG_PER_XP)
    return Character(
        xp=xp,
        level=level_on_curve(xp, XP_PER_LEVEL_STEP),
        muscles=_muscle_stats(counted, exercises, now=now),
        strength=_strength(counted),
    )


def _muscle_stats(
    sets: list[LiftedSet], exercises: dict[str, Exercise], *, now: datetime
) -> list[MuscleStats]:
    total = dict.fromkeys(MuscleGroup, 0.0)
    for lifted in sets:
        exercise = exercises[lifted.exercise_id]
        for group in exercise.primary_muscles:
            total[group] += 1
        for group in exercise.secondary_muscles:
            total[group] += volume.SECONDARY_SET_SHARE
    done = [volume.DoneSet(lifted.exercise_id, lifted.performed_at) for lifted in sets]
    statuses = volume.muscle_statuses(done, exercises, now=now)
    return [
        MuscleStats(
            group=status.group,
            total_sets=total[status.group],
            level=level_on_curve(total[status.group], SETS_PER_LEVEL_STEP),
            fatigue_percent=100 - status.recovery_percent,
        )
        for status in statuses
    ]


def _strength(sets: list[LiftedSet]) -> list[ExerciseStrength]:
    """Best estimated one-rep max per exercise, exercises in the order first done."""
    best: dict[str, float] = {}
    for lifted in sets:
        estimate = estimate_one_rep_max(lifted.weight_kg, lifted.reps)
        best[lifted.exercise_id] = max(best.get(lifted.exercise_id, 0.0), estimate)
    return [ExerciseStrength(exercise_id, kg) for exercise_id, kg in best.items()]
