"""FastAPI application: every route is mounted under /api."""

from fastapi import APIRouter, FastAPI

from app.api import auth, users, workouts

API_PREFIX = '/api'


def create_app() -> FastAPI:
    """Build the application with all routers mounted."""
    app = FastAPI(
        title='Gym assistant API',
        description='Logged-in requests carry the HttpOnly session cookie set by '
        '`POST /api/auth/login`.',
        docs_url=f'{API_PREFIX}/docs',
        openapi_url=f'{API_PREFIX}/openapi.json',
        redoc_url=None,
    )
    api = APIRouter(prefix=API_PREFIX)
    api.include_router(auth.router)
    api.include_router(users.router)
    api.include_router(workouts.router)
    app.include_router(api)
    return app


app = create_app()
