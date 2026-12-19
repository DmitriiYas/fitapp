"""One user can never see or change another user's workouts (KAN-89 acceptance criterion 1)."""

from uuid import uuid4

import pytest

from tests.integration.helpers import register_and_log_in


@pytest.fixture
def ada(make_client):
    client = make_client()
    register_and_log_in(client, 'ada@example.com')
    return client


@pytest.fixture
def bob(make_client):
    client = make_client()
    register_and_log_in(client, 'bob@example.com')
    return client


def set_body(planned_exercise_id, client_id=None):
    return {
        'client_id': str(client_id or uuid4()),
        'planned_exercise_id': planned_exercise_id,
        'weight_kg': 40,
        'reps': 12,
    }


def test_another_users_workout_is_not_visible(ada, bob):
    ada.post('/api/workouts/next')

    assert bob.get('/api/workouts/next').status_code == 404


def test_each_user_gets_their_own_workout(ada, bob):
    adas = ada.post('/api/workouts/next').json()
    bobs = bob.post('/api/workouts/next').json()

    assert adas['id'] != bobs['id']
    assert ada.get('/api/workouts/next').json()['id'] == adas['id']
    assert bob.get('/api/workouts/next').json()['id'] == bobs['id']


def test_a_set_cannot_be_logged_into_another_users_workout(ada, bob):
    adas_exercise = ada.post('/api/workouts/next').json()['exercises'][0]['id']
    bob.post('/api/workouts/next')

    response = bob.post('/api/workouts/next/sets', json=set_body(adas_exercise))

    assert response.status_code == 404
    assert ada.get('/api/workouts/next').json()['exercises'][0]['logged_sets'] == []


def test_the_same_client_id_from_two_users_stores_two_sets(ada, bob):
    client_id = uuid4()
    adas_exercise = ada.post('/api/workouts/next').json()['exercises'][0]['id']
    bobs_exercise = bob.post('/api/workouts/next').json()['exercises'][0]['id']

    adas_set = ada.post('/api/workouts/next/sets', json=set_body(adas_exercise, client_id))
    bobs_set = bob.post('/api/workouts/next/sets', json=set_body(bobs_exercise, client_id))

    assert adas_set.status_code == bobs_set.status_code == 201
    assert adas_set.json()['id'] != bobs_set.json()['id']
    assert bobs_set.json()['planned_exercise_id'] == bobs_exercise


def test_finishing_ends_only_ones_own_workout(ada, bob):
    ada.post('/api/workouts/next')
    bobs = bob.post('/api/workouts/next').json()

    ada.post('/api/workouts/next/finish')

    assert ada.get('/api/workouts/next').status_code == 404
    assert bob.get('/api/workouts/next').json()['id'] == bobs['id']


def test_finishing_without_a_planned_workout_does_not_touch_others(ada, bob):
    adas = ada.post('/api/workouts/next').json()

    assert bob.post('/api/workouts/next/finish').status_code == 404
    assert ada.get('/api/workouts/next').json()['id'] == adas['id']
