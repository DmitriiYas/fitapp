"""Each user reads and changes only their own account (KAN-15 acceptance criterion 3)."""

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


def test_each_session_sees_only_its_own_account(ada, bob):
    assert ada.get('/api/users/me').json()['email'] == 'ada@example.com'
    assert bob.get('/api/users/me').json()['email'] == 'bob@example.com'


def test_changing_own_e_mail_leaves_other_users_alone(ada, bob):
    response = ada.patch('/api/users/me', json={'email': 'ada.new@example.com'})

    assert response.status_code == 200
    assert response.json()['email'] == 'ada.new@example.com'
    assert ada.get('/api/users/me').json()['email'] == 'ada.new@example.com'
    assert bob.get('/api/users/me').json()['email'] == 'bob@example.com'


def test_cannot_take_over_another_users_e_mail(ada, bob):
    response = ada.patch('/api/users/me', json={'email': 'BOB@example.com'})

    assert response.status_code == 409
    assert ada.get('/api/users/me').json()['email'] == 'ada@example.com'


def test_fields_other_than_e_mail_cannot_be_changed(ada):
    response = ada.patch('/api/users/me', json={'email': 'ada@example.com', 'id': 2})

    assert response.status_code == 422


def test_change_needs_a_session(client):
    assert client.patch('/api/users/me', json={'email': 'x@example.com'}).status_code == 401


def test_one_user_logging_out_keeps_the_other_logged_in(ada, bob):
    ada.post('/api/auth/logout')

    assert ada.get('/api/users/me').status_code == 401
    assert bob.get('/api/users/me').status_code == 200


def test_no_route_takes_a_parameter_that_could_name_a_user(app):
    """Routes act on the session's user only: no path or query parameter to swap for another id."""
    operations = [op for path in app.openapi()['paths'].values() for op in path.values()]
    assert operations
    assert not [op['operationId'] for op in operations if op.get('parameters')]
