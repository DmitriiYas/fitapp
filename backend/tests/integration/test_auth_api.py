"""Sign-up, login, logout and the session cookie, through the HTTP API."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select, update

from app.models import LoginSession, User
from app.security import hash_session_token
from tests.integration.helpers import PASSWORD, log_in, register, register_and_log_in


def test_register_returns_the_account_without_password(client):
    response = register(client, 'Ada@Example.com')

    assert response.status_code == 201
    body = response.json()
    assert body['email'] == 'ada@example.com'
    assert body['birth_date'] == '1990-05-17'
    assert set(body) == {'id', 'email', 'birth_date', 'created_at'}


def test_register_stores_only_an_argon2id_hash(client, db_session_factory):
    register(client, 'ada@example.com')

    with db_session_factory() as db:
        stored = db.scalar(select(User.password_hash))
    assert stored.startswith('$argon2id$')
    assert PASSWORD not in stored


def test_register_refuses_an_e_mail_already_used_in_any_case(client):
    register(client, 'ada@example.com')

    response = register(client, 'ADA@example.com')

    assert response.status_code == 409


def test_register_refuses_users_under_the_minimum_age(client):
    today = datetime.now(UTC).date()
    fifteen = today.replace(year=today.year - 16) + timedelta(days=1)

    response = register(client, 'young@example.com', birth_date=fifteen.isoformat())

    assert response.status_code == 422


def test_register_accepts_a_user_turning_sixteen_today(client):
    today = datetime.now(UTC).date()
    # Feb 29 has no counterpart 16 years earlier; the test is about the boundary, not leap days.
    if (today.month, today.day) == (2, 29):
        today -= timedelta(days=1)
    sixteen = today.replace(year=today.year - 16)

    response = register(client, 'sixteen@example.com', birth_date=sixteen.isoformat())

    assert response.status_code == 201


def test_register_refuses_unknown_fields(client):
    assert register(client, 'ada@example.com', is_admin=True).status_code == 422


def test_register_rejects_a_short_password_and_a_bad_e_mail(client):
    assert register(client, 'ada@example.com', password='short').status_code == 422
    assert register(client, 'not-an-e-mail').status_code == 422


def test_login_sets_an_http_only_secure_lax_cookie(client):
    register(client, 'ada@example.com')

    response = log_in(client, 'ada@example.com')

    assert response.status_code == 204
    cookie = response.headers['set-cookie'].lower()
    assert cookie.startswith('session=')
    assert 'httponly' in cookie
    assert 'secure' in cookie
    assert 'samesite=lax' in cookie


def test_login_answers_the_same_for_wrong_password_and_unknown_e_mail(client):
    register(client, 'ada@example.com')

    wrong_password = log_in(client, 'ada@example.com', 'wrong password!')
    unknown_user = log_in(client, 'nobody@example.com')

    assert wrong_password.status_code == unknown_user.status_code == 401
    assert wrong_password.json() == unknown_user.json()
    assert 'set-cookie' not in wrong_password.headers


def test_login_e_mail_is_case_insensitive(client):
    register(client, 'ada@example.com')

    assert log_in(client, 'ADA@Example.com').status_code == 204


def test_me_needs_a_session(client):
    assert client.get('/api/users/me').status_code == 401


def test_me_rejects_a_made_up_token(client):
    client.cookies.set('session', 'made-up-token')

    assert client.get('/api/users/me').status_code == 401


def test_logout_deletes_the_session_and_ends_it_at_once(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    token = client.cookies['session']

    response = client.post('/api/auth/logout')

    assert response.status_code == 204
    with db_session_factory() as db:
        assert (
            db.scalar(
                select(LoginSession).where(LoginSession.token_hash == hash_session_token(token))
            )
            is None
        )
    client.cookies.set('session', token)
    assert client.get('/api/users/me').status_code == 401


def test_logout_tells_the_browser_to_drop_the_cookie(client):
    register_and_log_in(client, 'ada@example.com')

    cookie = client.post('/api/auth/logout').headers['set-cookie'].lower()

    assert cookie.startswith('session=')
    assert 'max-age=0' in cookie


def test_logging_in_again_ends_the_previous_session(client, make_client):
    register(client, 'ada@example.com')
    register_and_log_in(client, 'bob@example.com')
    bobs_token = client.cookies['session']

    assert log_in(client, 'ada@example.com').status_code == 204

    assert client.get('/api/users/me').json()['email'] == 'ada@example.com'
    holder_of_the_old_cookie = make_client()
    holder_of_the_old_cookie.cookies.set('session', bobs_token)
    assert holder_of_the_old_cookie.get('/api/users/me').status_code == 401


def test_a_failed_login_keeps_the_current_session(client):
    register_and_log_in(client, 'ada@example.com')

    assert log_in(client, 'ada@example.com', 'wrong password!').status_code == 401

    assert client.get('/api/users/me').status_code == 200


def test_login_removes_expired_sessions(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    with db_session_factory() as db:
        db.execute(update(LoginSession).values(expires_at=datetime.now(UTC) - timedelta(seconds=1)))
        db.commit()

    log_in(client, 'ada@example.com')

    with db_session_factory() as db:
        assert db.scalar(select(func.count()).select_from(LoginSession)) == 1


def test_logout_without_a_session_is_harmless(client):
    assert client.post('/api/auth/logout').status_code == 204


def test_an_expired_session_is_refused(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    with db_session_factory() as db:
        db.execute(update(LoginSession).values(expires_at=datetime.now(UTC) - timedelta(seconds=1)))
        db.commit()

    assert client.get('/api/users/me').status_code == 401


def test_session_token_is_stored_only_as_a_hash(client, db_session_factory):
    register_and_log_in(client, 'ada@example.com')
    token = client.cookies['session']

    with db_session_factory() as db:
        stored = db.scalar(select(LoginSession.token_hash))
    assert stored == hash_session_token(token)
    assert stored != token
