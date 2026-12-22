"""Finished workouts, newest first, through the HTTP API."""

import pytest

from app.planner.workout import load_template
from tests.integration.helpers import register_and_log_in
from tests.integration.test_workouts_api import prepare, record


@pytest.fixture
def ada(client):
    register_and_log_in(client, 'ada@example.com')
    return client


def do_workout(client, *, weight_kg):
    """Plan the next workout, log every planned set at `weight_kg`, and finish it."""
    workout = prepare(client)
    for exercise in workout['exercises']:
        for _ in range(exercise['sets']):
            assert record(client, exercise['id'], weight_kg=weight_kg).status_code == 201
    assert client.post('/api/workouts/next/finish').status_code == 200
    return workout['id']


def test_a_new_user_has_no_history(ada):
    response = ada.get('/api/workouts/history')

    assert response.status_code == 200
    assert response.json() == []


def test_history_lists_finished_workouts_newest_first_with_their_sets(ada):
    first = do_workout(ada, weight_kg=40)
    second = do_workout(ada, weight_kg=45)

    history = ada.get('/api/workouts/history').json()

    assert [workout['id'] for workout in history] == [second, first]
    template = load_template()
    newest = history[0]
    assert newest['status'] == 'done'
    assert [len(exercise['logged_sets']) for exercise in newest['exercises']] == [
        template.sets
    ] * len(template.exercises)
    assert {s['weight_kg'] for e in newest['exercises'] for s in e['logged_sets']} == {45}


def test_history_leaves_out_the_planned_workout(ada):
    do_workout(ada, weight_kg=40)
    prepare(ada)

    assert len(ada.get('/api/workouts/history').json()) == 1


def test_history_returns_at_most_limit_workouts(ada):
    do_workout(ada, weight_kg=40)
    latest = do_workout(ada, weight_kg=40)

    history = ada.get('/api/workouts/history', params={'limit': 1}).json()

    assert [workout['id'] for workout in history] == [latest]


@pytest.mark.parametrize('limit', [0, 201])
def test_history_refuses_a_limit_out_of_range(ada, limit):
    assert ada.get('/api/workouts/history', params={'limit': limit}).status_code == 422


def test_history_shows_only_ones_own_workouts(client, make_client):
    register_and_log_in(client, 'ada@example.com')
    do_workout(client, weight_kg=40)
    bob = make_client()
    register_and_log_in(bob, 'bob@example.com')

    assert bob.get('/api/workouts/history').json() == []


def test_history_needs_a_login(make_client):
    assert make_client().get('/api/workouts/history').status_code == 401
