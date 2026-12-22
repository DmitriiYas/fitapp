"""Application settings, read once from environment variables (or a local .env file).

Every setting the server uses lives here; other modules call `get_settings()` instead of
reading the environment themselves. `.env.example` lists each variable.
"""

from datetime import timedelta
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated server settings. Missing required values fail at startup, not mid-request."""

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')

    database_url: str = Field(min_length=1, description='SQLAlchemy URL, postgresql+psycopg://...')
    session_cookie_name: str = 'session'
    session_lifetime_hours: int = Field(default=24 * 14, gt=0)
    # Browsers drop Secure cookies on plain http, except on localhost (not in Safari).
    session_cookie_secure: bool = True
    # How many finished workouts GET /workouts/history returns, newest first.
    history_limit: int = Field(default=50, gt=0)
    # Only the demo seed script (`python -m app.seed`) reads this; the server never does.
    demo_account_password: SecretStr | None = None

    @property
    def session_lifetime(self) -> timedelta:
        """How long a session stays valid after login."""
        return timedelta(hours=self.session_lifetime_hours)


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings, loaded on first use."""
    return Settings()
