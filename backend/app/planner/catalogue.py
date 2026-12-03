"""Exercise catalogue: the exercises the planner may choose from, loaded from a data file."""
import dataclasses
import functools
import json
import pathlib

CATALOGUE_FILE = pathlib.Path(__file__).resolve().parent / 'data' / 'exercises.json'

# The 13 muscle groups the planner tracks for volume and recovery.
MUSCLE_GROUPS = frozenset({
    'chest', 'lats', 'upper-back', 'quadriceps', 'hamstrings', 'glutes', 'calves',
    'front-delts', 'side-delts', 'rear-delts', 'biceps', 'triceps', 'abs',
})


@dataclasses.dataclass(frozen=True)
class Exercise:
    """One catalogue entry; `equivalents` are ids of exercises that can replace it."""

    id: str
    name: str
    equipment: str
    primary_muscles: tuple[str, ...]
    secondary_muscles: tuple[str, ...]
    start_weight_kg: float
    weight_step_kg: float
    equivalents: tuple[str, ...]


def parse(entries: list[dict]) -> dict[str, Exercise]:
    """Build the catalogue keyed by id.

    Refused with ValueError: a duplicate id, an exercise without a primary muscle, a muscle that
    is not one of MUSCLE_GROUPS, and an equivalent that is not in the catalogue or shares no
    primary muscle with the exercise it replaces.
    """
    catalogue: dict[str, Exercise] = {}
    for entry in entries:
        exercise = Exercise(
            id=entry['id'],
            name=entry['name'],
            equipment=entry['equipment'],
            primary_muscles=tuple(entry['primary_muscles']),
            secondary_muscles=tuple(entry['secondary_muscles']),
            start_weight_kg=float(entry['start_weight_kg']),
            weight_step_kg=float(entry['weight_step_kg']),
            equivalents=tuple(entry['equivalents']),
        )
        _check_muscles(exercise)
        if exercise.id in catalogue:
            raise ValueError(f'duplicate exercise id {exercise.id!r}')
        catalogue[exercise.id] = exercise
    for exercise in catalogue.values():
        _check_equivalents(exercise, catalogue)
    return catalogue


def _check_muscles(exercise: Exercise) -> None:
    """Refuse an exercise without a primary muscle or with a muscle outside MUSCLE_GROUPS."""
    if not exercise.primary_muscles:
        raise ValueError(f'{exercise.id} has no primary muscle')
    unknown = sorted(set(exercise.primary_muscles + exercise.secondary_muscles) - MUSCLE_GROUPS)
    if unknown:
        raise ValueError(f'{exercise.id} lists unknown muscle groups {unknown}')


def _check_equivalents(exercise: Exercise, catalogue: dict[str, Exercise]) -> None:
    """Refuse an equivalent missing from the catalogue or sharing no primary muscle."""
    unknown = [other for other in exercise.equivalents if other not in catalogue]
    if unknown:
        raise ValueError(f'{exercise.id} lists unknown equivalents {unknown}')
    for other_id in exercise.equivalents:
        if not set(exercise.primary_muscles) & set(catalogue[other_id].primary_muscles):
            raise ValueError(f'{exercise.id} and {other_id}: equivalent shares no primary muscle')


@functools.cache
def load() -> dict[str, Exercise]:
    """The catalogue from the bundled data file, read once per process."""
    return parse(json.loads(CATALOGUE_FILE.read_text(encoding='utf-8')))
