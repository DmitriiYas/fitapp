"""The when-and-where schedule: the logged-in user reads their own training days (KAN-38)."""

from datetime import UTC, datetime, time

from sqlalchemy import select

from app.models import User
from app.schedule import STARTER_GYM, PlannedDay, ScheduleService
from tests.integration.helpers import register_and_log_in

PATH = '/api/users/me/training-days'


def set_schedule(db_session_factory, email, days):
    with db_session_factory() as db:
        user = db.scalar(select(User).where(User.email == email))
        ScheduleService(db).set_training_days(user, days)


def test_a_new_account_starts_with_three_days_from_today(client):
    register_and_log_in(client, 'ada@example.com')

    days = client.get(PATH).json()

    assert len(days) == 3
    assert datetime.now(UTC).isoweekday() in [day['weekday'] for day in days]
    assert {(day['start_time'], day['gym']) for day in days} == {('18:00:00', STARTER_GYM)}


def test_a_user_without_a_schedule_gets_an_empty_list(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    set_schedule(db_session_factory, 'ada@example.com', [])

    response = client.get(PATH)

    assert response.status_code == 200
    assert response.json() == []


def test_training_days_come_monday_first_with_time_and_gym(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    set_schedule(
        db_session_factory,
        'ada@example.com',
        [
            PlannedDay(weekday=5, start_time=time(7, 30), gym='Campus Gym'),
            PlannedDay(weekday=2, start_time=time(18, 0), gym='City Fitness'),
        ],
    )

    response = client.get(PATH)

    assert response.json() == [
        {'weekday': 2, 'start_time': '18:00:00', 'gym': 'City Fitness'},
        {'weekday': 5, 'start_time': '07:30:00', 'gym': 'Campus Gym'},
    ]


def test_setting_a_schedule_replaces_the_old_one(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    set_schedule(db_session_factory, 'ada@example.com', [PlannedDay(1, time(18, 0), 'Campus Gym')])

    set_schedule(db_session_factory, 'ada@example.com', [PlannedDay(3, time(9, 0), 'City Fitness')])

    assert client.get(PATH).json() == [
        {'weekday': 3, 'start_time': '09:00:00', 'gym': 'City Fitness'}
    ]


def test_another_users_schedule_is_not_visible(make_client, db_session_factory):
    ada, bob = make_client(), make_client()
    register_and_log_in(ada, 'ada@example.com')
    register_and_log_in(bob, 'bob@example.com')
    set_schedule(db_session_factory, 'ada@example.com', [PlannedDay(1, time(7, 0), 'City Fitness')])

    assert 'City Fitness' not in {day['gym'] for day in bob.get(PATH).json()}


def test_the_schedule_needs_a_session(client):
    assert client.get(PATH).status_code == 401
