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


def test_every_muscle_group_has_an_exercise_that_trains_it_first():
    trained = {muscle for exercise in catalogue.load().values()
               for muscle in exercise.primary_muscles}
    assert trained == catalogue.MUSCLE_GROUPS


def test_equivalent_without_a_shared_primary_muscle_is_refused():
    chest = {**ENTRY, 'id': 'chest', 'equivalents': ['legs']}
    legs = {**ENTRY, 'id': 'legs', 'primary_muscles': ['quadriceps']}
    with pytest.raises(ValueError, match='shares no primary muscle'):
        catalogue.parse([chest, legs])


def test_exercise_without_primary_muscle_is_refused():
    with pytest.raises(ValueError, match='no primary muscle'):
        catalogue.parse([{**ENTRY, 'primary_muscles': []}])


def test_unknown_muscle_group_is_refused():
    with pytest.raises(ValueError, match='unknown muscle groups'):
        catalogue.parse([{**ENTRY, 'secondary_muscles': ['forearms']}])
