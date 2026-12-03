"""Small request helpers shared by the integration tests."""

from fastapi.testclient import TestClient

PASSWORD = 'correct horse battery'


def register(client: TestClient, email: str, **overrides):
    """POST a sign-up form with valid defaults; `overrides` replace fields."""
    body = {'email': email, 'password': PASSWORD, 'confirms_age_16_or_older': True} | overrides
    return client.post('/api/auth/register', json=body)


def log_in(client: TestClient, email: str, password: str = PASSWORD):
    """POST the login form."""
    return client.post('/api/auth/login', json={'email': email, 'password': password})


def register_and_log_in(client: TestClient, email: str) -> None:
    """Create an account and leave `client` logged in as it."""
    assert register(client, email).status_code == 201
    assert log_in(client, email).status_code == 204
