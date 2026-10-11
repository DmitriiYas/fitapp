"""Alembic environment: migrates the database named by the app's settings."""
import logging.config

from alembic import context

from app import config, db, models  # noqa: F401  (models registers the tables on Base)

if context.config.config_file_name:
    logging.config.fileConfig(context.config.config_file_name)

# A URL passed by the caller (tests) wins over the environment.
DATABASE_URL = context.config.get_main_option('sqlalchemy.url') or config.settings().database_url


def run_offline() -> None:
    """Print the SQL instead of running it (`alembic upgrade head --sql`)."""
    context.configure(url=DATABASE_URL, target_metadata=db.Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_online() -> None:
    """Apply the migrations to the database."""
    with db.make_engine(DATABASE_URL).connect() as connection:
        context.configure(connection=connection, target_metadata=db.Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
