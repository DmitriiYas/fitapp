"""The Alembic migrations and the SQLAlchemy models describe the same schema."""

from alembic import command

from tests.integration.conftest import alembic_config


def test_models_match_the_migrations(engine):
    with engine.connect() as connection:
        command.check(alembic_config(connection))


def test_migrations_downgrade_and_upgrade_cleanly(engine):
    with engine.begin() as connection:
        command.downgrade(alembic_config(connection), 'base')
        command.upgrade(alembic_config(connection), 'head')
