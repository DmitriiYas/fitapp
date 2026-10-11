"""App factory: routes, the database session factory and the frontend files.

Run locally with `uvicorn --factory app.main:create_app --reload` from `backend/`.
"""
import logging
import pathlib

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import config, db
from app.api import exercises, health, workouts

FRONTEND_DIR = pathlib.Path(__file__).resolve().parents[2] / 'frontend'


def create_app(*, database_url: str | None = None) -> FastAPI:
    """Build the app; `database_url` overrides the setting, for tests."""
    settings = config.settings()
    logging.basicConfig(level=settings.log_level)
    app = FastAPI(title='Gym Assistant')
    app.state.session_factory = db.make_session_factory(database_url or settings.database_url)
    for module in (health, exercises, workouts):
        app.include_router(module.router)
    # Mounted last so /api routes win over files.
    app.mount('/', StaticFiles(directory=FRONTEND_DIR, html=True), name='frontend')
    return app
