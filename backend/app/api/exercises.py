"""Exercise catalogue, read-only."""
import dataclasses

from fastapi import APIRouter

from app.planner import catalogue

router = APIRouter()


@router.get('/api/exercises')
def list_exercises() -> list[dict]:
    """Every exercise in the catalogue, in file order."""
    return [dataclasses.asdict(exercise) for exercise in catalogue.load().values()]
