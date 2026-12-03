"""Password hashing and session tokens. No database or web code here."""

import hashlib
import secrets

from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

SESSION_TOKEN_BYTES = 32

_password_hash = PasswordHash((Argon2Hasher(),))
# Verified against when the e-mail is unknown, so a failed login takes as long either way.
_DUMMY_PASSWORD_HASH = _password_hash.hash(secrets.token_urlsafe(SESSION_TOKEN_BYTES))


def hash_password(password: str) -> str:
    """Return an Argon2id hash of `password` (salt and parameters included)."""
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    """Check `password` against a stored hash; `None` (unknown user) is always False."""
    if password_hash is None:
        _password_hash.verify(password, _DUMMY_PASSWORD_HASH)
        return False
    return _password_hash.verify(password, password_hash)


def new_session_token() -> str:
    """Return a fresh random token for the session cookie."""
    return secrets.token_urlsafe(SESSION_TOKEN_BYTES)


def hash_session_token(token: str) -> str:
    """Return the SHA-256 hex digest stored in the database instead of the token itself.

    A fast hash is enough here: the token is random, so it cannot be guessed offline.
    """
    return hashlib.sha256(token.encode()).hexdigest()
