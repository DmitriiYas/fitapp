"""Exercise catalogue: the bundled data is valid and bad data is refused."""
import pytest

from app.planner import catalogue

ENTRY = {
    'id': 'a', 'name': 'A', 'equipment': 'machine', 'primary_muscles': ['chest'],
    'secondary_muscles': [], 'start_weight_kg': 10, 'weight_step_kg': 5, 'equivalents': [],
}


def test_every_bundled_exercise_has_an_equivalent():
    exercises = catalogue.load()
    assert exercises
    assert all(exercise.equivalents for exercise in exercises.values())


def test_duplicate_id_is_refused():
    with pytest.raises(ValueError, match='duplicate'):
        catalogue.parse([ENTRY, ENTRY])


def test_unknown_equivalent_is_refused():
    with pytest.raises(ValueError, match='unknown equivalents'):
        catalogue.parse([{**ENTRY, 'equivalents': ['missing']}])
