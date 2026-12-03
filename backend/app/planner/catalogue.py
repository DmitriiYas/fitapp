"""Exercise catalogue: the exercises the planner may plan, read from a bundled data file.

The catalogue is data (FR-10.3): adding or changing an exercise is an edit of
`data/exercises.json`, never of this module. Every entry is checked when the file is read, so a
bad edit stops the server at the first load instead of producing a wrong workout later.
"""

import functools
import json
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator

CATALOGUE_FILE = Path(__file__).resolve().parent / 'data' / 'exercises.json'


class MuscleGroup(StrEnum):
    """The 13 muscle groups the planner counts for weekly volume and recovery."""

    CHEST = 'chest'
    LATS = 'lats'
    UPPER_BACK = 'upper-back'
    QUADRICEPS = 'quadriceps'
    HAMSTRINGS = 'hamstrings'
    GLUTES = 'glutes'
    CALVES = 'calves'
    FRONT_DELTS = 'front-delts'
    SIDE_DELTS = 'side-delts'
    REAR_DELTS = 'rear-delts'
    BICEPS = 'biceps'
    TRICEPS = 'triceps'
    ABS = 'abs'


class CatalogueError(ValueError):
    """The catalogue data breaks a rule; the message names the exercise and the rule."""


class Exercise(BaseModel):
    """One exercise. `equivalents` are ids of exercises that can replace it in the gym."""

    model_config = ConfigDict(frozen=True, extra='forbid')

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    equipment: str = Field(min_length=1)
    primary_muscles: frozenset[MuscleGroup] = Field(min_length=1)
    secondary_muscles: frozenset[MuscleGroup] = frozenset()
    start_weight_kg: float = Field(ge=0)
    # Progression adds this step, so zero would never progress and a negative step would go down.
    weight_step_kg: float = Field(gt=0)
    equivalents: tuple[str, ...] = Field(min_length=1)

    @model_validator(mode='after')
    def _not_its_own_equivalent(self) -> 'Exercise':
        if self.id in self.equivalents:
            raise ValueError('an exercise cannot be its own equivalent')
        return self


_ENTRIES = TypeAdapter(list[Exercise])


def parse(raw_entries: object) -> dict[str, Exercise]:
    """Check the raw entries and return the catalogue keyed by exercise id.

    Raises CatalogueError for a malformed entry, a duplicate id, an equivalent that is not in the
    catalogue, or an equivalent that trains none of the same primary muscles.
    """
    exercises = _validate_entries(raw_entries)
    catalogue = _index_by_id(exercises)
    for exercise in exercises:
        _check_equivalents(exercise, catalogue)
    return catalogue


@functools.cache
def load() -> dict[str, Exercise]:
    """The bundled catalogue, read and checked once per process."""
    return parse(json.loads(CATALOGUE_FILE.read_text(encoding='utf-8')))


def _validate_entries(raw_entries: object) -> list[Exercise]:
    try:
        return _ENTRIES.validate_python(raw_entries)
    except ValidationError as error:
        first = error.errors()[0]
        raise CatalogueError(
            f'{_describe_entry(raw_entries, first["loc"])}: {first["msg"]}'
        ) from error


def _describe_entry(raw_entries: object, location: tuple) -> str:
    """Name the broken entry by its id when it has one, else by its position in the file."""
    if not location or not isinstance(location[0], int):
        return 'catalogue'
    index = location[0]
    entry = raw_entries[index] if isinstance(raw_entries, list) else None
    entry_id = entry.get('id') if isinstance(entry, dict) else None
    field = '.'.join(str(part) for part in location[1:])
    name = f'exercise {entry_id!r}' if entry_id else f'entry {index}'
    return f'{name}, field {field}' if field else name


def _index_by_id(exercises: list[Exercise]) -> dict[str, Exercise]:
    catalogue: dict[str, Exercise] = {}
    for exercise in exercises:
        if exercise.id in catalogue:
            raise CatalogueError(f'exercise {exercise.id!r} appears twice')
        catalogue[exercise.id] = exercise
    return catalogue


def _check_equivalents(exercise: Exercise, catalogue: dict[str, Exercise]) -> None:
    for equivalent_id in exercise.equivalents:
        equivalent = catalogue.get(equivalent_id)
        if equivalent is None:
            raise CatalogueError(
                f'exercise {exercise.id!r} lists {equivalent_id!r} as an equivalent, '
                'but no such exercise exists'
            )
        if not exercise.primary_muscles & equivalent.primary_muscles:
            raise CatalogueError(
                f'exercise {exercise.id!r} lists {equivalent_id!r} as an equivalent, '
                'but they share no primary muscle'
            )
