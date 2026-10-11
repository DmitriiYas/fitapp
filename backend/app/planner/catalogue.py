"""Exercise catalogue: the exercises the planner may choose from, loaded from a data file."""
import dataclasses
import functools
import json
import pathlib

CATALOGUE_FILE = pathlib.Path(__file__).resolve().parent / 'data' / 'exercises.json'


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
    """Build the catalogue keyed by id; a duplicate id or an unknown equivalent is refused."""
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
        if exercise.id in catalogue:
            raise ValueError('duplicate exercise id %r' % exercise.id)
        catalogue[exercise.id] = exercise
    for exercise in catalogue.values():
        unknown = [other for other in exercise.equivalents if other not in catalogue]
        if unknown:
            raise ValueError('%s lists unknown equivalents %s' % (exercise.id, unknown))
    return catalogue


@functools.cache
def load() -> dict[str, Exercise]:
    """The catalogue from the bundled data file, read once per process."""
    return parse(json.loads(CATALOGUE_FILE.read_text(encoding='utf-8')))
