"""Settings from the environment: the only module that reads it. Every variable is in `.env.example`."""
import dataclasses
import functools
import os

DEFAULT_DATABASE_URL = 'sqlite:///./fitapp.db'
DEFAULT_LOG_LEVEL = 'INFO'


@dataclasses.dataclass(frozen=True)
class Settings:
    """Process-wide configuration, read once."""

    database_url: str
    log_level: str


@functools.cache
def settings() -> Settings:
    """Read the environment once; an empty value falls back to the default."""
    return Settings(
        database_url=os.environ.get('DATABASE_URL') or DEFAULT_DATABASE_URL,
        log_level=os.environ.get('LOG_LEVEL') or DEFAULT_LOG_LEVEL,
    )
