"""The demo seed script creates both demo accounts and can be run again."""

from datetime import UTC, datetime, timedelta

import pytest
from pydantic import SecretStr
from sqlalchemy import func, select

from app.models import LoggedSet, TrainingDay, User, Workout, WorkoutStatus
from app.planner.workout import load_template
from app.schedule import STARTER_GYM
from app.seed import (
    HISTORY_WEEKS,
    MISSED_REPS,
    NEW_USER_EMAIL,
    RETURNING_USER_EMAIL,
    SeedError,
    history_start_times,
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
def test_the_returning_demo_user_has_six_weeks_of_finished_workouts(db_session_factory):
    template = load_template()
    with db_session_factory() as db:
        user = db.scalar(select(User).where(User.email == RETURNING_USER_EMAIL))
        workouts = db.scalars(select(Workout).where(Workout.user_id == user.id)).all()
        sets = db.scalars(select(LoggedSet).where(LoggedSet.user_id == user.id)).all()

    assert len(workouts) == 3 * HISTORY_WEEKS
    assert all(workout.status == WorkoutStatus.DONE for workout in workouts)
    assert all(workout.finished_at < NOW for workout in workouts)
    assert min(workout.planned_for for workout in workouts) > NOW - timedelta(weeks=HISTORY_WEEKS)
    assert len(sets) == len(workouts) * len(template.exercises) * template.sets
    assert {logged_set.reps for logged_set in sets} == {
        template.target_reps,
        template.target_reps - MISSED_REPS,
    }


def test_the_history_is_oldest_first_and_in_the_past():
    times = history_start_times(NOW)

    assert times == sorted(times)
    assert times[-1] < NOW


@pytest.mark.usefixtures('seeded')
def test_the_returning_demo_user_gets_heavier_weights_from_the_history(make_client):
    client = make_client()
    log_in(client, RETURNING_USER_EMAIL, DEMO_PASSWORD)

    exercises = client.post('/api/workouts/next').json()['exercises']

    assert all('you did all' in exercise['explanation'] for exercise in exercises)
    # 18 workouts from 40 kg; the 6 short ones hold the weight, the other 12 add 5 kg each.
    assert exercises[0]['weight_kg'] == 100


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
    assert count(db_session_factory, Workout) == 3 * HISTORY_WEEKS
    assert (
        count(db_session_factory, LoggedSet)
        == 3 * HISTORY_WEEKS * len(load_template().exercises) * load_template().sets
    )
    assert count(db_session_factory, TrainingDay) == 9  # three each, Ada's starter days kept


@pytest.mark.parametrize('password', [None, 'short'])
def test_seed_refuses_a_missing_or_short_password(db_session_factory, settings, password):
    secret = SecretStr(password) if password else None
    bad_settings = settings.model_copy(update={'demo_account_password': secret})

    with db_session_factory() as db, pytest.raises(SeedError):
        seed(db, bad_settings, now=NOW)

    assert count(db_session_factory, User) == 0
