"""The next workout: prepare it, read it, record its sets and finish it, through the HTTP API."""

import threading
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from sqlalchemy import func, select

from app.models import LoggedSet
from app.planner import catalogue
from app.planner.workout import load_template
from tests.integration.helpers import log_in, register_and_log_in


@pytest.fixture
def ada(client):
    register_and_log_in(client, 'ada@example.com')
    return client


def prepare(client):
    """Plan the next workout and return its body."""
    response = client.post('/api/workouts/next')
    assert response.status_code in (200, 201)
    return response.json()


def record(client, planned_exercise_id, *, weight_kg=40, reps=12, client_id=None, rating=None):
    """POST one done set; a new client id unless one is given, a rating only if one is given."""
    body = {
        'client_id': str(client_id or uuid4()),
        'planned_exercise_id': planned_exercise_id,
        'weight_kg': weight_kg,
        'reps': reps,
    }
    if rating is not None:
        body['rating'] = rating
    return client.post('/api/workouts/next/sets', json=body)


def test_a_new_user_has_no_next_workout(ada):
    response = ada.get('/api/workouts/next')

    assert response.status_code == 404
    assert response.json() == {'detail': 'No workout is planned.'}


def test_preparing_plans_the_fixed_workout_at_start_weights(ada):
    response = ada.post('/api/workouts/next')

    assert response.status_code == 201
    workout = response.json()
    assert workout['status'] == 'planned'
    assert workout['started_at'] is None
    exercises = workout['exercises']
    assert [exercise['exercise_id'] for exercise in exercises] == list(load_template().exercises)
    assert [exercise['position'] for exercise in exercises] == [1, 2, 3]
    leg_press = exercises[0]
    assert leg_press['exercise_name'] == 'Leg press'
    assert leg_press['sets'] == load_template().sets
    assert leg_press['target_reps'] == load_template().target_reps
    assert leg_press['weight_kg'] == 40
    assert leg_press['explanation'] == '40 kg: first time, so it starts light.'
    assert leg_press['logged_sets'] == []


def test_preparing_again_returns_the_same_workout(ada):
    first = prepare(ada)

    response = ada.post('/api/workouts/next')

    assert response.status_code == 200
    assert response.json()['id'] == first['id']


def test_the_next_workout_can_be_read_after_preparing(ada):
    prepared = prepare(ada)

    response = ada.get('/api/workouts/next')

    assert response.status_code == 200
    assert response.json() == prepared


def test_recording_a_set_stores_it_under_its_exercise(ada):
    leg_press = prepare(ada)['exercises'][0]

    response = record(ada, leg_press['id'], weight_kg=42.5, reps=10)

    assert response.status_code == 201
    stored = response.json()
    assert stored['exercise_id'] == 'leg-press'
    assert stored['planned_exercise_id'] == leg_press['id']
    assert stored['weight_kg'] == 42.5
    assert stored['reps'] == 10
    workout = ada.get('/api/workouts/next').json()
    assert workout['started_at'] is not None
    assert workout['exercises'][0]['logged_sets'] == [stored]


def test_sets_are_listed_in_the_order_they_were_done(ada):
    leg_press_id = prepare(ada)['exercises'][0]['id']

    for reps in (12, 11, 10):
        record(ada, leg_press_id, reps=reps)

    logged = ada.get('/api/workouts/next').json()['exercises'][0]['logged_sets']
    assert [logged_set['reps'] for logged_set in logged] == [12, 11, 10]


def test_resending_a_set_stores_it_once(ada, db_session_factory):
    leg_press_id = prepare(ada)['exercises'][0]['id']
    client_id = uuid4()

    first = record(ada, leg_press_id, client_id=client_id)
    again = record(ada, leg_press_id, client_id=client_id, reps=5)

    assert again.status_code == 201
    assert again.json() == first.json()
    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(LoggedSet)) == 1


def test_a_set_needs_a_planned_workout(ada):
    response = record(ada, 1)

    assert response.status_code == 404
    assert response.json() == {'detail': 'No workout is planned.'}


def test_a_set_of_an_exercise_outside_the_workout_is_refused(ada):
    prepare(ada)

    response = record(ada, 999_999)

    assert response.status_code == 404
    assert response.json() == {'detail': 'This exercise is not part of your next workout.'}


@pytest.mark.parametrize(
    'change',
    [
        {'weight_kg': -1},
        {'weight_kg': 10_000},
        {'weight_kg': 20.125},
        {'reps': -1},
        {'reps': 101},
        {'client_id': 'not-a-uuid'},
        {'exercise_id': 'leg-press'},
    ],
)
def test_an_invalid_set_is_refused(ada, change):
    leg_press_id = prepare(ada)['exercises'][0]['id']
    body = {
        'client_id': str(uuid4()),
        'planned_exercise_id': leg_press_id,
        'weight_kg': 40,
        'reps': 12,
    } | change

    assert ada.post('/api/workouts/next/sets', json=body).status_code == 422


def test_finishing_returns_every_set_and_the_kg_lifted(ada):
    exercises = prepare(ada)['exercises']
    record(ada, exercises[0]['id'], weight_kg=40, reps=12)
    record(ada, exercises[0]['id'], weight_kg=40, reps=10)
    record(ada, exercises[1]['id'], weight_kg=22.5, reps=8)

    response = ada.post('/api/workouts/next/finish')

    assert response.status_code == 200
    summary = response.json()
    assert summary['set_count'] == 3
    assert summary['total_kg'] == 40 * 12 + 40 * 10 + 22.5 * 8
    assert summary['sets'] == [
        {'exercise_id': 'leg-press', 'exercise_name': 'Leg press', 'weight_kg': 40, 'reps': 12},
        {'exercise_id': 'leg-press', 'exercise_name': 'Leg press', 'weight_kg': 40, 'reps': 10},
        {
            'exercise_id': 'chest-press',
            'exercise_name': 'Chest press machine',
            'weight_kg': 22.5,
            'reps': 8,
        },
    ]
    assert summary['started_at'] is not None
    assert summary['finished_at'] >= summary['started_at']


def test_a_workout_without_sets_can_be_finished(ada):
    prepare(ada)

    summary = ada.post('/api/workouts/next/finish').json()

    assert summary['set_count'] == 0
    assert summary['total_kg'] == 0


def test_after_finishing_nothing_is_planned_and_sets_are_refused(ada):
    leg_press_id = prepare(ada)['exercises'][0]['id']
    ada.post('/api/workouts/next/finish')

    assert ada.get('/api/workouts/next').status_code == 404
    assert record(ada, leg_press_id).status_code == 404
    assert ada.post('/api/workouts/next/finish').status_code == 404


def test_a_new_workout_can_be_prepared_after_finishing(ada):
    first = prepare(ada)
    ada.post('/api/workouts/next/finish')

    second = prepare(ada)

    assert second['id'] != first['id']
    assert second['status'] == 'planned'


@pytest.mark.parametrize(
    ('method', 'path'),
    [
        ('get', '/api/workouts/next'),
        ('post', '/api/workouts/next'),
        ('post', '/api/workouts/next/sets'),
        ('post', '/api/workouts/next/finish'),
    ],
)
def test_every_workout_route_needs_a_session(client, method, path):
    assert client.request(method, path).status_code == 401


def test_preparing_twice_at_once_plans_one_workout(make_client):
    """A double tap, or React running an effect twice, must not plan two workouts."""
    browsers = [make_client() for _ in range(6)]
    register_and_log_in(browsers[0], 'ada@example.com')
    for browser in browsers[1:]:
        assert log_in(browser, 'ada@example.com').status_code == 204
    start = threading.Barrier(len(browsers))

    def prepare_at_once(browser):
        start.wait()
        return browser.post('/api/workouts/next')

    with ThreadPoolExecutor(len(browsers)) as pool:
        responses = list(pool.map(prepare_at_once, browsers))

    assert sorted(response.status_code for response in responses) == [200] * 5 + [201]
    assert len({response.json()['id'] for response in responses}) == 1


def test_after_doing_every_set_the_next_workout_is_one_step_heavier(ada):
    first = prepare(ada)
    for exercise in first['exercises']:
        for _ in range(exercise['sets']):
            response = record(
                ada,
                exercise['id'],
                weight_kg=exercise['weight_kg'],
                reps=exercise['target_reps'],
            )
            assert response.status_code == 201
    ada.post('/api/workouts/next/finish')

    leg_press = prepare(ada)['exercises'][0]

    assert leg_press['weight_kg'] == 45
    assert leg_press['explanation'] == '45 kg: you did all 3 × 12 last time.'


def test_after_a_missed_rep_the_next_workout_keeps_the_weight(ada):
    leg_press_id = prepare(ada)['exercises'][0]['id']
    for reps in (12, 12, 11):
        record(ada, leg_press_id, weight_kg=40, reps=reps)
    ada.post('/api/workouts/next/finish')

    leg_press = prepare(ada)['exercises'][0]

    assert leg_press['weight_kg'] == 40


def test_a_planned_exercise_says_how_much_lower_weight_takes_off(ada):
    exercises = catalogue.load()

    for planned in prepare(ada)['exercises']:
        assert planned['weight_step_kg'] == exercises[planned['exercise_id']].weight_step_kg


def test_a_set_without_a_rating_was_done_as_planned(ada):
    leg_press_id = prepare(ada)['exercises'][0]['id']

    stored = record(ada, leg_press_id).json()

    assert stored['rating'] is None


@pytest.mark.parametrize('rating', ['too_easy', 'too_hard'])
def test_the_rating_is_saved_with_the_set(ada, rating):
    leg_press_id = prepare(ada)['exercises'][0]['id']

    stored = record(ada, leg_press_id, rating=rating).json()

    assert stored['rating'] == rating
    logged = ada.get('/api/workouts/next').json()['exercises'][0]['logged_sets']
    assert [logged_set['rating'] for logged_set in logged] == [rating]


@pytest.mark.parametrize('rating', ['ok', 'too-easy', 'TOO_HARD', ''])
def test_an_unknown_rating_is_refused(ada, rating):
    leg_press_id = prepare(ada)['exercises'][0]['id']

    assert record(ada, leg_press_id, rating=rating).status_code == 422


def test_resending_a_set_keeps_its_first_rating(ada):
    leg_press_id = prepare(ada)['exercises'][0]['id']
    client_id = uuid4()

    record(ada, leg_press_id, client_id=client_id, rating='too_hard')
    again = record(ada, leg_press_id, client_id=client_id, rating='too_easy')

    assert again.json()['rating'] == 'too_hard'


def test_a_set_rated_too_hard_keeps_the_next_workout_at_the_same_weight(ada):
    leg_press_id = prepare(ada)['exercises'][0]['id']
    record(ada, leg_press_id, weight_kg=40, reps=12)
    record(ada, leg_press_id, weight_kg=40, reps=12)
    record(ada, leg_press_id, weight_kg=40, reps=12, rating='too_hard')
    ada.post('/api/workouts/next/finish')

    leg_press = prepare(ada)['exercises'][0]

    assert leg_press['weight_kg'] == 40
    assert leg_press['explanation'] == '40 kg again: a set felt too hard last time.'
