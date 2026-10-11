"""Health check for local runs and, later, the host's liveness probe."""
from fastapi import APIRouter

router = APIRouter()


@router.get('/api/health')
def health() -> dict[str, str]:
    """Answers while the process is up; does not touch the database."""
    return {'status': 'ok'}
