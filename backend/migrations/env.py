"""Alembic environment: migrates the database named by the app's settings."""

import logging.config

from alembic import context
from sqlalchemy import Connection

from app.db import get_engine
from app.models import Base


def run_migrations(connection: Connection) -> None:
    """Run pending migrations on `connection` in one transaction."""
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


connection = context.config.attributes.get('connection')
if connection is None:
    # Run from the command line: log as alembic.ini says. Tests pass a connection and keep
    # their own logging.
    logging.config.fileConfig(context.config.config_file_name)
    with get_engine().connect() as new_connection:
        run_migrations(new_connection)
else:
    run_migrations(connection)
