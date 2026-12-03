"""Unit tests for password hashing and session tokens."""

from app import security
from app.security import (
    hash_password,
    hash_session_token,
    new_session_token,
    verify_password,
)


def test_password_hash_is_argon2id_and_not_the_password():
    password_hash = hash_password('correct horse battery')
    assert password_hash.startswith('$argon2id$')
    assert 'correct horse battery' not in password_hash


def test_verify_password_accepts_only_the_right_password():
    password_hash = hash_password('correct horse battery')
    assert verify_password('correct horse battery', password_hash)
    assert not verify_password('wrong horse battery', password_hash)


def test_verify_password_for_unknown_user_is_false():
    assert not verify_password('anything', None)


def test_session_tokens_are_random_and_stored_hashed():
    token = new_session_token()
    assert token != new_session_token()
    assert hash_session_token(token) == hash_session_token(token)
    assert token not in hash_session_token(token)


def test_unknown_user_still_costs_one_hash_check(monkeypatch):
    """Without the dummy check, a login for an unknown e-mail would answer measurably faster."""
    checked = []

    class RecordingHasher:
        def verify(self, password, password_hash):
            checked.append(password_hash)
            return True

    # The module-level hasher is the only seam; patching it keeps the real call path.
    monkeypatch.setattr(security, '_password_hash', RecordingHasher())

    assert not security.verify_password('anything', None)
    assert len(checked) == 1
