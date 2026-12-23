"""Weekly volume and recovery per muscle group: rules 7 and 8 of the planner specification.

- Weekly volume: the sets of the last 7 days, counted 1 for each primary muscle of the exercise
  and `SECONDARY_SET_SHARE` for each secondary muscle, against a target of `WEEKLY_TARGET_SETS`.
- Recovery: a group is recovered `RECOVERY_HOURS` after the last set that trained it as a primary
  muscle. A group never trained that way counts as fully recovered.

The numbers are the specification's suggested values (docs/planner-spec.md, rules 7 and 8).
Everything here is a pure function of its inputs.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.planner.catalogue import Exercise, MuscleGroup

SECONDARY_SET_SHARE = 0.5
WEEKLY_TARGET_SETS = 10
RECOVERY_HOURS = 48
VOLUME_WINDOW = timedelta(days=7)


@dataclass(frozen=True)
class DoneSet:
    """One logged set, as far as volume and recovery need it: which exercise and when."""

    exercise_id: str
    performed_at: datetime


@dataclass(frozen=True)
class MuscleStatus:
    """One muscle group's last 7 days: weighted sets against the target, and its recovery.

    `recovery_percent` runs from 0 (just trained) to 100 (recovered); `last_trained_at` is the
    last set that trained the group as a primary muscle, or None if there was none.
    """

    group: MuscleGroup
    weekly_sets: float
    target_sets: int
    last_trained_at: datetime | None
    recovery_percent: int

    @property
    def recovered(self) -> bool:
        return self.recovery_percent >= 100


def muscle_statuses(
    sets: Iterable[DoneSet], exercises: dict[str, Exercise], *, now: datetime
) -> list[MuscleStatus]:
    """Volume and recovery of all 13 muscle groups at `now`, in `MuscleGroup` order.

    Sets of exercises missing from the catalogue and sets after `now` are ignored.
    """
    weekly = dict.fromkeys(MuscleGroup, 0.0)
    last_trained: dict[MuscleGroup, datetime] = {}
    for done in sets:
        exercise = exercises.get(done.exercise_id)
        if exercise is None or done.performed_at > now:
            continue
        if now - done.performed_at < VOLUME_WINDOW:
            _add_volume(weekly, exercise)
        for group in exercise.primary_muscles:
            if group not in last_trained or done.performed_at > last_trained[group]:
                last_trained[group] = done.performed_at
    return [
        MuscleStatus(
            group=group,
            weekly_sets=weekly[group],
            target_sets=WEEKLY_TARGET_SETS,
            last_trained_at=last_trained.get(group),
            recovery_percent=_recovery_percent(last_trained.get(group), now),
        )
        for group in MuscleGroup
    ]


def _add_volume(weekly: dict[MuscleGroup, float], exercise: Exercise) -> None:
    for group in exercise.primary_muscles:
        weekly[group] += 1
    for group in exercise.secondary_muscles:
        weekly[group] += SECONDARY_SET_SHARE


def _recovery_percent(last_trained_at: datetime | None, now: datetime) -> int:
    if last_trained_at is None:
        return 100
    hours = (now - last_trained_at).total_seconds() / 3600
    return min(100, int(hours * 100 / RECOVERY_HOURS))
