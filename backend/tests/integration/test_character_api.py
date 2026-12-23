"""The logged-in user's character stats (KAN-58)."""

from uuid import uuid4

from tests.integration.helpers import register_and_log_in

PATH = '/api/users/me/character'


def log_chest_press(client, *, weight_kg, reps):
    workout = client.post('/api/workouts/next').json()
    chest_press = next(e for e in workout['exercises'] if e['exercise_id'] == 'chest-press')
    response = client.post(
        '/api/workouts/next/sets',
        json={
            'client_id': str(uuid4()),
            'planned_exercise_id': chest_press['id'],
            'weight_kg': weight_kg,
            'reps': reps,
        },
    )
    assert response.status_code == 201


def test_a_new_user_is_level_1_with_no_xp(client):
    register_and_log_in(client, 'ada@example.com')

    character = client.get(PATH).json()

    assert character['xp'] == 0
    assert character['level'] == {
        'level': 1,
        'current': 0,
        'level_start': 0,
        'next_level_start': 100,
    }
    assert len(character['muscles']) == 13
    assert character['strength'] == []


def test_each_logged_set_updates_the_stats(client):
    register_and_log_in(client, 'ada@example.com')
    log_chest_press(client, weight_kg=50, reps=12)

    character = client.get(PATH).json()

    assert character['xp'] == 60  # 600 kg
    chest = next(m for m in character['muscles'] if m['group'] == 'chest')
    assert chest['total_sets'] == 1
    assert chest['fatigue_percent'] == 100
    assert character['strength'] == [
        {'exercise_id': 'chest-press', 'exercise_name': 'Chest press machine', 'one_rep_max_kg': 70}
    ]

    log_chest_press(client, weight_kg=50, reps=12)

    assert client.get(PATH).json()['xp'] == 120


def test_the_character_needs_a_login(make_client):
    assert make_client().get(PATH).status_code == 401
