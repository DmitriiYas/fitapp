"""Next-workout planner: a fixed full-body workout whose weights follow the user's own log.

Which exercises, how many sets and how many reps come from `data/demo_workout.json`. The weight
of each exercise follows rules R7 and R8 of the planner specification, trimmed to the demo:

- an exercise the user has never done starts at its catalogue start weight;
- if every planned set of the last session reached the target reps, the weight goes up one step;
- otherwise the weight stays the same.

Everything here is a pure function of its inputs: the same log always gives the same workout.
"""

import functools
import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.planner import catalogue
from app.planner.catalogue import Exercise

TEMPLATE_FILE = Path(__file__).resolve().parent / 'data' / 'demo_workout.json'


class TemplateError(ValueError):
    """The workout template breaks a rule; the message names the field or the exercise."""


class WorkoutTemplate(BaseModel):
    """The exercises of every workout, in order, and the sets and reps each one gets."""

    model_config = ConfigDict(frozen=True, extra='forbid')

    exercises: tuple[str, ...] = Field(min_length=1)
    sets: int = Field(gt=0)
    target_reps: int = Field(gt=0)


@dataclass(frozen=True)
class LoggedSet:
    """One set the user did: the exercise, the weight, the reps and the day."""

    exercise_id: str
    weight_kg: float
    reps: int
    performed_on: date

    def __post_init__(self) -> None:
        if self.weight_kg < 0 or self.reps < 0:
            raise ValueError(f'a logged set of {self.exercise_id!r} has a negative weight or reps')


@dataclass(frozen=True)
class PlannedExercise:
    """One exercise of the next workout, with the one-line reason for its weight."""

    exercise_id: str
    sets: int
    reps: int
    weight_kg: float
    explanation: str


def parse_template(raw_template: object, exercises: dict[str, Exercise]) -> WorkoutTemplate:
    """Check the raw template against the catalogue and return it.

    Raises TemplateError for a malformed field, an exercise missing from the catalogue, or an
    exercise listed twice.
    """
    try:
        template = WorkoutTemplate.model_validate(raw_template)
    except ValidationError as error:
        first = error.errors()[0]
        field = '.'.join(str(part) for part in first['loc'])
        raise TemplateError(f'workout template, field {field}: {first["msg"]}') from error
    for exercise_id in template.exercises:
        if exercise_id not in exercises:
            raise TemplateError(
                f'workout template lists {exercise_id!r}, which is not in the catalogue'
            )
    if len(set(template.exercises)) != len(template.exercises):
        raise TemplateError('workout template lists the same exercise twice')
    return template


@functools.cache
def load_template() -> WorkoutTemplate:
    """The bundled template, read and checked against the bundled catalogue once per process."""
    return parse_template(json.loads(TEMPLATE_FILE.read_text(encoding='utf-8')), catalogue.load())


def plan_workout(
    log: Iterable[LoggedSet], template: WorkoutTemplate, exercises: dict[str, Exercise]
) -> tuple[PlannedExercise, ...]:
    """Plan the next workout from the user's log, in template order.

    `template` must have been checked against `exercises` by `parse_template`. Sets of exercises
    that are not in the template are ignored. The order of the log does not matter.
    """
    history = _sets_by_exercise(log)
    return tuple(
        _plan_exercise(exercises[exercise_id], history.get(exercise_id, ()), template)
        for exercise_id in template.exercises
    )


def _sets_by_exercise(log: Iterable[LoggedSet]) -> dict[str, list[LoggedSet]]:
    history: dict[str, list[LoggedSet]] = {}
    for logged_set in log:
        history.setdefault(logged_set.exercise_id, []).append(logged_set)
    return history


def _plan_exercise(
    exercise: Exercise, history: Sequence[LoggedSet], template: WorkoutTemplate
) -> PlannedExercise:
    last_session = _last_session(history)
    if not last_session:
        weight = exercise.start_weight_kg
        explanation = f'{weight:g} kg: first time, so it starts light.'
    else:
        # The lightest set of the session is the weight the user actually managed throughout.
        last_weight = min(logged_set.weight_kg for logged_set in last_session)
        if _all_planned_sets_done(last_session, template):
            weight = round(last_weight + exercise.weight_step_kg, 2)
            explanation = (
                f'{weight:g} kg: you did all {template.sets} × {template.target_reps} last time.'
            )
        else:
            weight = last_weight
            explanation = (
                f'{weight:g} kg again: finish all {template.sets} × {template.target_reps} '
                'to go up.'
            )
    return PlannedExercise(
        exercise_id=exercise.id,
        sets=template.sets,
        reps=template.target_reps,
        weight_kg=weight,
        explanation=explanation,
    )


def _last_session(history: Sequence[LoggedSet]) -> list[LoggedSet]:
    """The sets done on the most recent day the exercise was trained."""
    if not history:
        return []
    last_day = max(logged_set.performed_on for logged_set in history)
    return [logged_set for logged_set in history if logged_set.performed_on == last_day]


def _all_planned_sets_done(session: Sequence[LoggedSet], template: WorkoutTemplate) -> bool:
    full_sets = sum(1 for logged_set in session if logged_set.reps >= template.target_reps)
    return full_sets >= template.sets
