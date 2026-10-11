"""Request dependencies shared by the routes."""
from collections.abc import Iterator

from fastapi import Request
from sqlalchemy.orm import Session

from app.db import session_scope


def get_session(request: Request) -> Iterator[Session]:
    """A database session for one request, from the factory the app was built with."""
    yield from session_scope(request.app.state.session_factory)
