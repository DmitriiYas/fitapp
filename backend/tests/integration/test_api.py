"""API against a real SQLite file migrated by Alembic: today's workout, logging a set, progression."""
import pathlib

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.main import create_app
from app.planner import catalogue
from app.planner.progression import SETS_PER_EXERCISE, TARGET_REPS

BACKEND_DIR = pathlib.Path(__file__).resolve().parents[2]


@pytest.fixture
def client(tmp_path):
    database_url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    alembic_config = Config(str(BACKEND_DIR / 'alembic.ini'))
    alembic_config.set_main_option('script_location', str(BACKEND_DIR / 'migrations'))
    alembic_config.set_main_option('sqlalchemy.url', database_url)
    command.upgrade(alembic_config, 'head')
    with TestClient(create_app(database_url=database_url)) as test_client:
        yield test_client


def test_health(client):
    assert client.get('/api/health').json() == {'status': 'ok'}


def test_frontend_is_served_at_root(client):
    response = client.get('/')
    assert response.status_code == 200
    assert 'text/html' in response.headers['content-type']


def test_full_sets_at_target_raise_the_next_planned_weight(client):
    planned = client.get('/api/workouts/today').json()[0]
    assert planned['weight_kg'] == catalogue.load()[planned['exercise_id']].start_weight_kg
    for _ in range(SETS_PER_EXERCISE):
        response = client.post('/api/sets', json={
            'exercise_id': planned['exercise_id'], 'weight_kg': planned['weight_kg'],
            'reps': TARGET_REPS})
        assert response.status_code == 201
    replanned = client.get('/api/workouts/today').json()[0]
    step = catalogue.load()[planned['exercise_id']].weight_step_kg
    assert replanned['weight_kg'] == planned['weight_kg'] + step


def test_unknown_exercise_is_refused(client):
    response = client.post('/api/sets', json={'exercise_id': 'nope', 'weight_kg': 10, 'reps': 5})
    assert response.status_code == 422
