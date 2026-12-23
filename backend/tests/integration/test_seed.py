"""The demo seed script creates both demo accounts and can be run again."""

from datetime import UTC, datetime

import pytest
from pydantic import SecretStr
from sqlalchemy import func, select

from app.models import LoggedSet, TrainingDay, User, Workout, WorkoutStatus
from app.planner.workout import load_template
from app.schedule import STARTER_GYM
from app.seed import (
    LAST_WORKOUT_AGE,
    NEW_USER_EMAIL,
    RETURNING_USER_EMAIL,
    SeedError,
    seed,
)
from tests.integration.helpers import log_in, register_and_log_in

DEMO_PASSWORD = 'demo password 123'
NOW = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)


@pytest.fixture
def demo_settings(settings):
    return settings.model_copy(update={'demo_account_password': SecretStr(DEMO_PASSWORD)})


@pytest.fixture
def seeded(db_session_factory, demo_settings):
    with db_session_factory() as db:
        seed(db, demo_settings, now=NOW)


def count(db_session_factory, model, *conditions):
    with db_session_factory() as db:
        return db.scalar(select(func.count()).select_from(model).where(*conditions))


@pytest.mark.usefixtures('seeded')
def test_both_demo_accounts_can_log_in(make_client):
    for email in (NEW_USER_EMAIL, RETURNING_USER_EMAIL):
        assert log_in(make_client(), email, DEMO_PASSWORD).status_code == 204


@pytest.mark.usefixtures('seeded')
def test_the_new_demo_user_has_nothing_logged(make_client):
    client = make_client()
    log_in(client, NEW_USER_EMAIL, DEMO_PASSWORD)

    assert client.get('/api/workouts/next').status_code == 404


@pytest.mark.usefixtures('seeded')
def test_the_returning_demo_user_did_last_weeks_workout_in_full(db_session_factory):
    with db_session_factory() as db:
        user = db.scalar(select(User).where(User.email == RETURNING_USER_EMAIL))
        workout = db.scalar(select(Workout).where(Workout.user_id == user.id))
        sets = db.scalars(select(LoggedSet).where(LoggedSet.user_id == user.id)).all()

    assert workout.status == WorkoutStatus.DONE
    assert workout.planned_for == NOW - LAST_WORKOUT_AGE
    assert workout.finished_at < NOW
    assert len(sets) == len(load_template().exercises) * load_template().sets
    assert {logged_set.exercise_id for logged_set in sets} == set(load_template().exercises)
    assert all(logged_set.reps == load_template().target_reps for logged_set in sets)


@pytest.mark.usefixtures('seeded')
def test_the_returning_demo_user_gets_a_heavier_workout(make_client):
    client = make_client()
    log_in(client, RETURNING_USER_EMAIL, DEMO_PASSWORD)

    exercises = client.post('/api/workouts/next').json()['exercises']

    assert all('you did all' in exercise['explanation'] for exercise in exercises)
    assert exercises[0]['weight_kg'] == 45


@pytest.mark.usefixtures('seeded')
def test_both_demo_users_train_today_and_two_more_days(make_client):
    for email in (NEW_USER_EMAIL, RETURNING_USER_EMAIL):
        client = make_client()
        log_in(client, email, DEMO_PASSWORD)

        days = client.get('/api/users/me/training-days').json()

        assert [day['weekday'] for day in days] == [2, 4, 7]  # NOW is a Sunday: Sun, Tue, Thu
        assert {(day['start_time'], day['gym']) for day in days} == {('18:00:00', STARTER_GYM)}


def test_running_again_recreates_the_demo_accounts_and_keeps_other_users(
    make_client, db_session_factory, demo_settings
):
    register_and_log_in(make_client(), 'ada@example.com')
    for _ in range(2):
        with db_session_factory() as db:
            seed(db, demo_settings, now=NOW)

    assert count(db_session_factory, User) == 3
    assert count(db_session_factory, Workout) == 1
    assert (
        count(db_session_factory, LoggedSet)
        == len(load_template().exercises) * load_template().sets
    )
    assert count(db_session_factory, TrainingDay) == 9  # three each, Ada's starter days kept


@pytest.mark.parametrize('password', [None, 'short'])
def test_seed_refuses_a_missing_or_short_password(db_session_factory, settings, password):
    secret = SecretStr(password) if password else None
    bad_settings = settings.model_copy(update={'demo_account_password': secret})

    with db_session_factory() as db, pytest.raises(SeedError):
        seed(db, bad_settings, now=NOW)

    assert count(db_session_factory, User) == 0
