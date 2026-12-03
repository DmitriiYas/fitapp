"""Exercise catalogue: the bundled file is valid, and each kind of bad entry is refused clearly."""

import pytest

from app.planner.catalogue import CatalogueError, MuscleGroup, load, parse


def make_entry(exercise_id: str, **changes) -> dict:
    """A valid catalogue entry, with `changes` applied on top."""
    entry = {
        'id': exercise_id,
        'name': exercise_id.title(),
        'equipment': 'machine',
        'primary_muscles': ['chest'],
        'secondary_muscles': [],
        'start_weight_kg': 20,
        'weight_step_kg': 5,
        'equivalents': ['other'],
    }
    return {**entry, **changes}


def valid_pair(**changes) -> list[dict]:
    """Two exercises that are each other's equivalent; `changes` go to the first."""
    return [
        make_entry('first', **{'equivalents': ['second'], **changes}),
        make_entry('second', equivalents=['first']),
    ]


# The bundled data file


def test_bundled_catalogue_loads():
    assert load()


def test_every_muscle_group_is_the_primary_muscle_of_some_exercise():
    trained = set().union(*(exercise.primary_muscles for exercise in load().values()))
    assert trained == set(MuscleGroup)


# Rules checked when the catalogue is read


def test_valid_pair_is_accepted():
    catalogue = parse(valid_pair())
    assert catalogue['first'].equivalents == ('second',)


def test_missing_field_names_the_exercise_and_the_field():
    entries = valid_pair()
    del entries[0]['equipment']
    with pytest.raises(CatalogueError, match=r"exercise 'first', field equipment"):
        parse(entries)


def test_entry_without_an_id_is_named_by_its_position():
    entries = valid_pair()
    del entries[1]['id']
    with pytest.raises(CatalogueError, match=r'entry 1, field id'):
        parse(entries)


def test_unknown_field_is_refused():
    with pytest.raises(CatalogueError, match='field difficulty'):
        parse(valid_pair(difficulty='hard'))


def test_unknown_muscle_group_is_refused():
    with pytest.raises(CatalogueError, match='secondary_muscles'):
        parse(valid_pair(secondary_muscles=['forearms']))


def test_exercise_without_a_primary_muscle_is_refused():
    with pytest.raises(CatalogueError, match='primary_muscles'):
        parse(valid_pair(primary_muscles=[]))


def test_exercise_without_an_equivalent_is_refused():
    with pytest.raises(CatalogueError, match='equivalents'):
        parse(valid_pair(equivalents=[]))


@pytest.mark.parametrize('step', [0, -5])
def test_weight_step_that_cannot_progress_is_refused(step):
    with pytest.raises(CatalogueError, match='weight_step_kg'):
        parse(valid_pair(weight_step_kg=step))


def test_negative_start_weight_is_refused():
    with pytest.raises(CatalogueError, match='start_weight_kg'):
        parse(valid_pair(start_weight_kg=-1))


def test_exercise_listed_as_its_own_equivalent_is_refused():
    with pytest.raises(CatalogueError, match='its own equivalent'):
        parse(valid_pair(equivalents=['first']))


def test_duplicate_id_is_refused():
    entries = valid_pair() + [make_entry('first', equivalents=['second'])]
    with pytest.raises(CatalogueError, match="'first' appears twice"):
        parse(entries)


def test_equivalent_missing_from_the_catalogue_is_refused():
    with pytest.raises(CatalogueError, match='no such exercise'):
        parse(valid_pair(equivalents=['missing']))


def test_equivalent_sharing_no_primary_muscle_is_refused():
    with pytest.raises(CatalogueError, match='share no primary muscle'):
        parse(valid_pair(primary_muscles=['quadriceps']))


def test_catalogue_that_is_not_a_list_is_refused():
    with pytest.raises(CatalogueError, match='catalogue'):
        parse({'exercises': []})
