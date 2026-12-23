"""Weekly volume and recovery of the logged-in user's muscle groups (KAN-44)."""

from uuid import uuid4

from tests.integration.helpers import register_and_log_in

PATH = '/api/users/me/muscles'


def test_a_new_user_sees_all_13_groups_empty_and_recovered(client):
    register_and_log_in(client, 'ada@example.com')

    groups = client.get(PATH).json()

    assert len(groups) == 13
    assert all(group['weekly_sets'] == 0 and group['recovered'] for group in groups)


def test_logged_sets_count_for_their_muscles(client):
    register_and_log_in(client, 'ada@example.com')
    workout = client.post('/api/workouts/next').json()
    chest_press = next(e for e in workout['exercises'] if e['exercise_id'] == 'chest-press')
    for _ in range(2):
        client.post(
            '/api/workouts/next/sets',
            json={
                'client_id': str(uuid4()),
                'planned_exercise_id': chest_press['id'],
                'weight_kg': 20,
                'reps': 12,
            },
        )

    groups = {group['group']: group for group in client.get(PATH).json()}

    assert groups['chest']['weekly_sets'] == 2
    assert groups['chest']['recovered'] is False
    assert groups['triceps']['weekly_sets'] == 1
    assert groups['triceps']['recovered'] is True


def test_another_users_sets_are_not_counted(make_client):
    ada, bob = make_client(), make_client()
    register_and_log_in(ada, 'ada@example.com')
    register_and_log_in(bob, 'bob@example.com')
    workout = ada.post('/api/workouts/next').json()
    ada.post(
        '/api/workouts/next/sets',
        json={
            'client_id': str(uuid4()),
            'planned_exercise_id': workout['exercises'][0]['id'],
            'weight_kg': 40,
            'reps': 12,
        },
    )

    assert all(group['weekly_sets'] == 0 for group in bob.get(PATH).json())


def test_the_muscles_need_a_session(client):
    assert client.get(PATH).status_code == 401
